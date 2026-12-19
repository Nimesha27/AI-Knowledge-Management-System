from fastapi import APIRouter
from pydantic import BaseModel

from apps.api.services.query_service import query_with_context

router = APIRouter()


class QueryRequest(BaseModel):
    query: str
    session_id: str | None = None
    top_k: int = 5


@router.post("/query")
def query(request: QueryRequest):
    result = query_with_context(
        query=request.query,
        top_k=request.top_k,
        session_id=request.session_id,
    )

    return result