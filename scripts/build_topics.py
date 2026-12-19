import json
from pathlib import Path
from collections import defaultdict

import numpy as np
from sklearn.cluster import KMeans


INPUT_PATH = Path("data/chunks_with_embeddings.json")
OUTPUT_PATH = Path("data/topics.json")

NUM_TOPICS = 6


def load_chunks():
    with open(INPUT_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_topic_title(chunks):
    words = []

    for chunk in chunks:
        text = chunk.get("text", "").lower()
        for word in text.split():
            clean = word.strip(".,!?()[]{}:;\"'")
            if len(clean) > 5:
                words.append(clean)

    common = {}

    for word in words:
        common[word] = common.get(word, 0) + 1

    top_words = sorted(common.items(), key=lambda x: x[1], reverse=True)[:3]

    if not top_words:
        return "General Topic"

    return " / ".join(word.title() for word, _ in top_words)


def build_topics():
    chunks = load_chunks()

    chunks_with_embeddings = [
        chunk for chunk in chunks
        if "embedding" in chunk and chunk.get("text")
    ]

    embeddings = np.array([chunk["embedding"] for chunk in chunks_with_embeddings])

    topic_count = min(NUM_TOPICS, len(chunks_with_embeddings))

    kmeans = KMeans(
        n_clusters=topic_count,
        random_state=42,
        n_init="auto"
    )

    labels = kmeans.fit_predict(embeddings)

    grouped = defaultdict(list)

    for label, chunk in zip(labels, chunks_with_embeddings):
        grouped[int(label)].append(chunk)

    topics = []

    for topic_index, topic_chunks in grouped.items():
        title = build_topic_title(topic_chunks)

        topic = {
            "topic_id": f"topic_{topic_index}",
            "title": title,
            "summary": f"This topic groups {len(topic_chunks)} related chunks.",
            "chunk_count": len(topic_chunks),
            "chunks": [
                {
                    "chunk_id": chunk.get("chunk_id"),
                    "doc_id": chunk.get("doc_id"),
                    "title": chunk.get("title"),
                    "preview": chunk.get("text", "")[:300],
                    "metadata": chunk.get("metadata", {}),
                    "files": chunk.get("files", []),
                }
                for chunk in topic_chunks
            ],
        }

        topics.append(topic)

    OUTPUT_PATH.parent.mkdir(exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(topics, f, indent=2, ensure_ascii=False)

    print(f"Created {len(topics)} topics")
    print(f"Saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    build_topics()
