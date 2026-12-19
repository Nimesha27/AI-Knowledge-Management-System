import json
import requests
from pathlib import Path

from apps.api.config import settings


TOPICS_PATH = Path("data/topics.json")
OUTPUT_PATH = Path("data/knowledge_objects.json")


def load_topics():
    with open(TOPICS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_topic_context(topic: dict, max_chunks: int = 8) -> str:
    chunks = topic.get("chunks", [])[:max_chunks]

    parts = []

    for index, chunk in enumerate(chunks, start=1):
        parts.append(
            f"""
[Source {index}]
Title: {chunk.get("title", "Untitled")}
Content:
{chunk.get("preview", "")}
""".strip()
        )

    return "\n\n---\n\n".join(parts)


def generate_knowledge_summary(topic: dict) -> str:
    context = build_topic_context(topic)

    prompt = f"""
You are Lunim KMS Knowledge Object Builder.

Create a useful knowledge object from this topic.

Use ONLY the provided sources.

Topic title:
{topic.get("title")}

Sources:
{context}

Return in this format:

Summary:


Key points:
- ...
- ...
- ...

Supporting sources:
- [Source 1]
- [Source 2]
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
        timeout=180,
    )

    response.raise_for_status()
    return response.json()["response"]


def build_knowledge_objects():
    topics = load_topics()
    knowledge_objects = []

    for topic in topics:
        summary = generate_knowledge_summary(topic)

        knowledge_objects.append({
            "knowledge_id": topic.get("topic_id"),
            "title": topic.get("title"),
            "summary": summary,
            "chunk_count": topic.get("chunk_count"),
            "chunks": topic.get("chunks", []),
        })

        print(f"Built knowledge object: {topic.get('title')}")

    OUTPUT_PATH.parent.mkdir(exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(knowledge_objects, f, indent=2, ensure_ascii=False)

    print(f"Saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    build_knowledge_objects()
