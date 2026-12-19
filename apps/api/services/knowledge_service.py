import json
from pathlib import Path


KNOWLEDGE_PATH = Path("data/knowledge_objects.json")


def load_knowledge_objects() -> list[dict]:
    if not KNOWLEDGE_PATH.exists():
        return []

    with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def search_knowledge_objects(query: str) -> list[dict]:
    objects = load_knowledge_objects()
    query_terms = query.lower().split()

    scored = []

    for obj in objects:
        text = (
            obj.get("title", "") + " " +
            obj.get("summary", "")
        ).lower()

        score = sum(1 for term in query_terms if term in text)

        if score > 0:
            scored.append({
                **obj,
                "score": score,
            })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored
