import json
from pathlib import Path


TOPICS_PATH = Path("data/topics.json")


def load_topics() -> list[dict]:
    if not TOPICS_PATH.exists():
        return []

    with open(TOPICS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def search_topics(query: str) -> list[dict]:
    topics = load_topics()
    query_terms = query.lower().split()

    scored = []

    for topic in topics:
        text = (
            topic.get("title", "") + " " +
            topic.get("summary", "") + " " +
            " ".join(chunk.get("preview", "") for chunk in topic.get("chunks", []))
        ).lower()

        score = sum(1 for term in query_terms if term in text)

        if score > 0:
            scored.append({
                **topic,
                "score": score,
            })

    scored.sort(key=lambda x: x["score"], reverse=True)

    return scored
