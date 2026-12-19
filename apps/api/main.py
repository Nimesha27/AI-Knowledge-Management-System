from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import RedirectResponse
from connectors.notion.fetcher import NotionFetcher
import numpy as np
import requests
import time
from fastapi import HTTPException
from apps.api.config import settings
from apps.api.logger import logger
from apps.api.cache import get_embedding_model, get_reranker_model, load_chunks

from apps.api.services.memory_service import (
    create_session_id,
    save_message,
    build_history_context,
    get_history,
    clear_session,
    init_memory_db,
)
from apps.api.services.topic_service import load_topics, search_topics
from apps.api.services.knowledge_service import (
    load_knowledge_objects,
    search_knowledge_objects,
)
from apps.api.services.insight_service import generate_insights, load_insights
from fastapi import Depends
from storage.database import init_db
from apps.api.middleware.auth import get_current_user
from apps.api.services.auth_service import (
    create_user,
    authenticate_user,
    create_access_token,
)
from apps.api.services.organisation_service import (
    get_user_organisation_id,
    list_organisation_users,
)
from apps.api.middleware.permissions import require_role
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler
from apps.api.middleware.rate_limit import limiter
from fastapi import Request
from apps.api.services.monitoring_service import (
    log_event,
    load_events,
    build_monitoring_summary,
)
from apps.api.services.auth_service import (
    create_user,
    authenticate_user,
    create_access_token,
    create_user_with_role,
    update_user_role,
)
from apps.api.services.auth_service import (
    create_user,
    authenticate_user,
    create_access_token,
    create_user_with_role,
    update_user_role,
    delete_user,
)

app = FastAPI(title="Lunim KMS API")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

logger.info("Lunim KMS API starting...")
init_memory_db()
logger.info("Conversation memory database initialized")
init_db()
logger.info("Main database initialized")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = get_embedding_model()
reranker = get_reranker_model()

logger.info("Embedding and reranker models loaded")


def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


class SearchRequest(BaseModel):
    query: str
    session: str | None = None
    category: str | None = None
    meaningful_only: bool = False
    top_k: int = 5


class RegisterRequest(BaseModel):
    email: str
    full_name: str
    password: str
    organisation_name: str


class LoginRequest(BaseModel):
    email: str
    password: str
    

class CreateOrganisationUserRequest(BaseModel):
    email: str
    full_name: str
    password: str
    role: str = "member"


class UpdateUserRoleRequest(BaseModel):
    role: str
    

@app.get("/health")
def health():
    return {"status": "ok"}

def run_search(request: SearchRequest):
    start_time = time.time()

    try:
        chunks = load_chunks()
    except FileNotFoundError as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail=str(e))

    try:
        query_embedding = model.encode(request.query).tolist()
        scored_chunks = []

        for chunk in chunks:
            meta = chunk.get("metadata", {})

            if request.session and meta.get("session") != request.session:
                continue

            if request.category and request.category not in meta.get("category", []):
                continue

            if request.meaningful_only and not meta.get("has_meaningful_content", False):
                continue

            if "embedding" not in chunk or "text" not in chunk:
                continue

            score = cosine_similarity(query_embedding, chunk["embedding"])

            if score >= settings.min_score:
                scored_chunks.append((score, chunk))

        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        candidate_chunks = scored_chunks[: settings.max_candidates]

        if not candidate_chunks:
            return {
                "results": [],
                "message": "No sufficiently relevant results found for this query.",
            }

        rerank_pairs = [
            [request.query, chunk["text"][:1500]]
            for _, chunk in candidate_chunks
        ]

        rerank_scores = reranker.predict(rerank_pairs)

        reranked = []
        for (embedding_score, chunk), rerank_score in zip(candidate_chunks, rerank_scores):
            reranked.append((float(rerank_score), embedding_score, chunk))

        reranked.sort(key=lambda x: x[0], reverse=True)

        results = []

        for rerank_score, embedding_score, chunk in reranked[: request.top_k]:
            text = chunk.get("text", "")
            preview = text[:300].replace("\n", " ")

            results.append({
                "score": round(float(embedding_score), 4),
                "rerank_score": round(float(rerank_score), 4),
                "title": chunk.get("title", "Untitled"),
                "preview": preview,
                "text": text,
                "metadata": chunk.get("metadata", {}),
                "files": chunk.get("files", []),
            })

        logger.info(
            f"Search completed | query='{request.query}' | results={len(results)} | time={round(time.time() - start_time, 2)}s"
        )

        return {
            "results": results,
            "message": None,
        }

    except Exception as e:
        logger.exception("Search failed")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@app.post("/search")
def search(
    request: SearchRequest,
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin", "member"])
    return run_search(request)

    
class QueryWithAnswerRequest(BaseModel):
    query: str
    session_id: str | None = None
    session: str | None = None
    category: str | None = None
    meaningful_only: bool = True
    top_k: int = 5


def build_context_from_results(results):
    limited_results = results[: settings.max_context_chunks]
    context_parts = []

    for index, item in enumerate(limited_results, start=1):
        metadata = item.get("metadata", {})
        text = item.get("text", "")[: settings.max_context_chars]

        context_parts.append(
            f"""
[Source {index}]
Title: {item.get("title", "Untitled")}
Embedding Score: {item.get("score")}
Rerank Score: {item.get("rerank_score")}
Session: {metadata.get("session", "Unknown")}
Category: {metadata.get("category", "Unknown")}

Content:
{text}
""".strip()
        )

    return "\n\n---\n\n".join(context_parts)

def generate_grounded_answer(query: str, context: str, history_context: str = ""):
    prompt = f"""
You are Lunim KMS, a grounded organisational knowledge assistant.

Answer the user's question using ONLY:
1. the provided source context
2. the relevant previous conversation history

Do NOT use outside knowledge.

Conversation history:
{history_context}

Current user question:
{query}

Available sources:
{context}

STRICT RULES:
1. Use only the provided sources and relevant conversation history.
2. Do not guess.
3. Do not add unsupported claims.
4. If the sources contain partial but useful evidence, answer using that evidence and clearly say the answer is based on limited sources.
5. Only say "There is not enough information in the available sources to answer this confidently." when the sources are completely unrelated.
6. Cite factual claims using [Source 1], [Source 2], etc.
7. If the user asks a follow-up question, use conversation history to understand what "that", "those", or "it" refers to.
8. Keep the answer clear and understandable for a non-technical user.

Answer format:
Short answer:
Supporting evidence:
Sources:
"""

    payload = {
        "model": settings.ollama_model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "top_p": 0.8,
        },
    }

    max_retries = 2

    for attempt in range(max_retries + 1):
        try:
            response = requests.post(
                settings.ollama_url,
                json=payload,
                timeout=120,
            )

            response.raise_for_status()
            return response.json()["response"]

        except requests.exceptions.RequestException as e:
            logger.warning(f"Ollama request failed | attempt={attempt + 1} | error={str(e)}")

            if attempt == max_retries:
                return (
                    "LLM generation failed. Ollama may not be running or the local model may be unavailable. "
                    f"Error: {str(e)}"
                )

            time.sleep(1)
            
def rewrite_query(query: str) -> str:
    expansions = {
        "onboarding": "onboarding user setup first experience confusion friction guidance",
        "trust": "trust credibility confidence reliability concerns problems",
        "recommendations": "recommendations suggestions improvements actions next steps",
        "issues": "issues problems pain points blockers friction challenges",
    }

    rewritten = query

    for keyword, expansion in expansions.items():
        if keyword.lower() in query.lower():
            rewritten += f" {expansion}"

    return rewritten

@app.post("/query_with_answer")
@limiter.limit("20/minute")
def query_with_answer(
    request: Request,
    body: QueryWithAnswerRequest,
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin", "member"])
    start_time = time.time()

    try:
        session_id = body.session_id or create_session_id()
        history_context = build_history_context(session_id)

        save_message(session_id, "user", body.query)

        rewritten_query = rewrite_query(body.query)

        search_response = run_search(
            SearchRequest(
                query=rewritten_query,
                session=body.session,
                category=body.category,
                meaningful_only=body.meaningful_only,
                top_k=min(body.top_k, settings.max_context_chunks),
            )
        )

        results = search_response.get("results", [])

        if not results:
            answer = "There is not enough information in the available sources to answer this confidently."

            save_message(session_id, "assistant", answer)

            return {
                "session_id": session_id,
                "answer": answer,
                "sources": [],
                "message": search_response.get("message"),
            }

        context = build_context_from_results(results)

        answer = generate_grounded_answer(
            body.query,
            context,
            history_context,
        )

        save_message(session_id, "assistant", answer)

        logger.info(
            f"Query answered | session_id='{session_id}' | query='{body.query}' | sources={len(results)} | time={round(time.time() - start_time, 2)}s"
        )

        log_event(
            "query_answered",
            {
                "user_id": current_user.get("user_id"),
                "organisation_id": current_user.get("organisation_id"),
                "query": body.query,
                "source_count": len(results),
                "session_id": session_id,
            },
        )

        return {
            "session_id": session_id,
            "answer": answer,
            "sources": results,
            "context": context,
            "rewritten_query": rewritten_query,
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.exception("query_with_answer failed")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate answer: {str(e)}",
        )    
    
@app.get("/attachments/notion")
def open_notion_attachment(page_id: str, file_index: int):
    try:
        fetcher = NotionFetcher()
        page = fetcher.get_page(page_id)

        files_prop = page.get("properties", {}).get("Video&files", {})
        files = files_prop.get("files", [])

        if file_index < 0 or file_index >= len(files):
            raise HTTPException(
                status_code=404,
                detail="Attachment index not found."
            )

        file = files[file_index]
        file_type = file.get("type")
        file_data = file.get(file_type, {}) if file_type else {}
        fresh_url = file_data.get("url")

        if fresh_url:
            return RedirectResponse(fresh_url)

        raise HTTPException(
            status_code=404,
            detail="Attachment has no fresh URL available."
        )

    except HTTPException:
        raise

    except Exception as e:
        logger.exception("Failed to refresh attachment URL")

        raise HTTPException(
            status_code=500,
            detail="Failed to refresh Notion attachment URL."
        )
    


@app.get("/health/full")
def full_health():
    health_status = {
        "api": "ok",
        "data_loaded": False,
        "ollama": False,
    }

    try:
        chunks = load_chunks()
        health_status["data_loaded"] = len(chunks) > 0
        health_status["chunk_count"] = len(chunks)
    except Exception as e:
        health_status["data_error"] = str(e)

    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        health_status["ollama"] = response.status_code == 200
    except Exception as e:
        health_status["ollama_error"] = str(e)

    return health_status

@app.get("/conversations/{session_id}")
def get_conversation(session_id: str):
    return {
        "session_id": session_id,
        "history": get_history(session_id, limit=50),
    }
    
@app.delete("/conversations/{session_id}")
def delete_conversation(
    session_id: str,
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin", "member"])

    clear_session(session_id)

    return {
        "session_id": session_id,
        "message": "Conversation deleted successfully"
    }  

@app.get("/topics")
def get_topics(
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin", "member", "viewer"])

    return load_topics()


@app.get("/topics/search")
def topic_search_endpoint(
    query: str,
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin", "member", "viewer"])
    return {
        "query": query,
        "topics": search_topics(query)
    }

@app.get("/knowledge")
def get_knowledge_objects(
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin", "member", "viewer"])

    return {
        "knowledge_objects": load_knowledge_objects()
    }

@app.get("/knowledge/search")
def search_knowledge(
    query: str,
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin", "member", "viewer"])
    return {
        "query": query,
        "knowledge_objects": search_knowledge_objects(query)
    }  

@app.post("/insights/generate")
@limiter.limit("3/hour")
def generate_insight_report(
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin"])

    result = generate_insights()

    log_event(
        "insights_generated",
        {
            "user_id": current_user.get("user_id"),
            "organisation_id": current_user.get("organisation_id"),
        },
    )

    return result


@app.get("/insights")
def get_insights_endpoint(
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin", "member", "viewer"])

    return load_insights()

@app.post("/auth/register")
def register(request: RegisterRequest):
    try:
        user = create_user(
            email=request.email,
            full_name=request.full_name,
            password=request.password,
            organisation_name=request.organisation_name,
        )

        token = create_access_token(user)

        return {
            "user": user,
            "access_token": token,
            "token_type": "bearer",
        }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Registration failed: {str(e)}",
        )


@app.post("/auth/login")
@limiter.limit("5/minute")
def login(
    request: Request,
    body: LoginRequest,
):
    user = authenticate_user(body.email, body.password)

    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user)

    return {
        "user": user,
        "access_token": token,
        "token_type": "bearer",
    }


@app.get("/auth/me")
def me(current_user: dict = Depends(get_current_user)):
    return {
        "user": current_user
    }

@app.get("/organisation/me")
def my_organisation(current_user: dict = Depends(get_current_user)):
    return {
        "organisation_id": current_user["organisation_id"],
        "user": current_user,
    }


@app.get("/organisation/users")
def organisation_users(current_user: dict = Depends(get_current_user)):
    organisation_id = get_user_organisation_id(current_user)

    return {
        "organisation_id": organisation_id,
        "users": list_organisation_users(organisation_id),
    }  



@app.get("/monitoring/events")
def get_monitoring_events(
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin"])

    return {
        "events": load_events(limit=100)
    }

@app.post("/organisation/users/create")
def create_organisation_user(
    request: CreateOrganisationUserRequest,
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin"])

    user = create_user_with_role(
        email=request.email,
        full_name=request.full_name,
        password=request.password,
        organisation_id=current_user["organisation_id"],
        role=request.role,
    )

    return {
        "message": "User created successfully",
        "user": user,
    }


@app.patch("/organisation/users/{user_id}/role")
def change_user_role(
    user_id: int,
    request: UpdateUserRoleRequest,
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin"])

    updated_user = update_user_role(
        user_id=user_id,
        organisation_id=current_user["organisation_id"],
        role=request.role,
    )

    if not updated_user:
        raise HTTPException(
            status_code=404,
            detail="User not found in your organisation",
        )

    return {
        "message": "User role updated successfully",
        "user": updated_user,
    }

@app.delete("/organisation/users/{user_id}")
def delete_organisation_user(
    user_id: int,
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin"])

    if int(current_user["user_id"]) == int(user_id):
        raise HTTPException(
            status_code=400,
            detail="You cannot delete your own account.",
        )

    deleted = delete_user(
        user_id=user_id,
        organisation_id=current_user["organisation_id"],
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="User not found in your organisation.",
        )

    return {
        "message": "User deleted successfully",
        "user_id": user_id,
    }
    
@app.get("/monitoring/summary")
def get_monitoring_summary(
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin"])

    return build_monitoring_summary()

@app.get("/monitoring/logs")
def get_monitoring_logs(
    current_user: dict = Depends(get_current_user),
):
    require_role(current_user, ["admin"])

    return {
        "logs": load_events(limit=500)
    }