import json
import requests
from pathlib import Path
from datetime import datetime

from apps.api.config import settings


KNOWLEDGE_PATH = Path("data/knowledge_objects.json")
INSIGHTS_PATH = Path("data/insights.json")


def load_knowledge_objects() -> list[dict]:
    if not KNOWLEDGE_PATH.exists():
        return []

    with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_insight_context(max_objects: int = 10) -> str:
    objects = load_knowledge_objects()[:max_objects]

    parts = []

    for index, obj in enumerate(objects, start=1):
        parts.append(
            f"""
[Knowledge Object {index}]
Title: {obj.get("title", "Untitled")}
Summary:
{obj.get("summary", "")[:2000]}
""".strip()
        )

    return "\n\n---\n\n".join(parts)


def generate_insights() -> dict:
    context = build_insight_context()

    prompt = f"""
You are Lunim KMS Insight Engine.

Analyze the provided knowledge objects and generate strategic organisational insights.

Use ONLY the provided context.

Extract:
1. recurring issues
2. trends
3. behavioural patterns
4. key themes
5. recommended actions

Rules:
- Do not invent information.
- If evidence is weak, say so.
- Include references like [Knowledge Object 1].
- Keep the output useful for non-technical stakeholders.

Context:
{context}

Return in this format:

Executive summary:


Recurring issues:
- ...

Trends:
- ...

Behavioural patterns:
- ...

Key themes:
- ...

Recommended actions:
- ...

Evidence:
- ...
"""

    response = requests.post(
        settings.ollama_url,
        json={
            "model": settings.ollama_model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "top_p": 0.8,
            },
        },
        timeout=240,
    )

    response.raise_for_status()

    insights = {
        "generated_at": datetime.utcnow().isoformat(),
        "status": "generated",
        "insights": response.json()["response"],
    }

    INSIGHTS_PATH.parent.mkdir(exist_ok=True)

    with open(INSIGHTS_PATH, "w", encoding="utf-8") as f:
        json.dump(insights, f, indent=2, ensure_ascii=False)

    return insights


def load_insights() -> dict:
    if not INSIGHTS_PATH.exists():
        return {
            "status": "empty",
            "message": "No insights generated yet.",
        }

    with open(INSIGHTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
