import json
import re
from pathlib import Path


def clean_text(text: str) -> str:
    if not text:
        return ""

    # Fix escaped newlines like "\n"
    text = text.replace("\\n", "\n")

    # Remove isolated broken characters caused by bad parsing
    text = re.sub(r"\bn\b", "", text)
    text = re.sub(r"\bF\b", "", text)

    # Normalize whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()


def split_into_paragraphs(text: str) -> list[str]:
    paragraphs = re.split(r"\n\s*\n", text)
    return [p.strip() for p in paragraphs if p.strip()]


def split_long_paragraph(paragraph: str, chunk_size: int = 800) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", paragraph)

    chunks = []
    current_chunk = ""

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        if len(current_chunk) + len(sentence) + 1 <= chunk_size:
            current_chunk = f"{current_chunk} {sentence}".strip()
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = sentence

    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks


def chunk_text(text: str, chunk_size: int = 800) -> list[str]:
    text = clean_text(text)

    if not text:
        return []

    paragraphs = split_into_paragraphs(text)

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:
        if len(paragraph) > chunk_size:
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
                current_chunk = ""

            chunks.extend(split_long_paragraph(paragraph, chunk_size))
            continue

        if len(current_chunk) + len(paragraph) + 2 <= chunk_size:
            current_chunk = f"{current_chunk}\n\n{paragraph}".strip()
        else:
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            current_chunk = paragraph

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


def main():
    input_path = Path("data/clean_documents.json")
    output_path = Path("data/chunks.json")

    with open(input_path, "r", encoding="utf-8") as f:
        documents = json.load(f)

    all_chunks = []

    for doc in documents:
        doc_chunks = chunk_text(doc.get("content", ""))

        for i, chunk in enumerate(doc_chunks):
            all_chunks.append({
                "chunk_id": f"{doc['id']}_{i}",
                "doc_id": doc["id"],
                "title": doc["title"],
                "text": chunk,
                "metadata": doc["metadata"],
                "files": doc.get("files", []),
            })

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, indent=2, ensure_ascii=False)

    print(f"Created {len(all_chunks)} chunks")
    print(f"Saved to {output_path}")


if __name__ == "__main__":
    main()