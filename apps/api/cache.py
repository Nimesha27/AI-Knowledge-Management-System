from functools import lru_cache
import json
from pathlib import Path

from sentence_transformers import SentenceTransformer, CrossEncoder

from apps.api.config import settings


@lru_cache(maxsize=1)
def get_embedding_model():
    return SentenceTransformer(settings.embedding_model)


@lru_cache(maxsize=1)
def get_reranker_model():
    return CrossEncoder(settings.reranker_model)


@lru_cache(maxsize=1)
def load_chunks():
    path = Path(settings.data_path)

    if not path.exists():
        raise FileNotFoundError(f"{settings.data_path} not found")

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def clear_chunk_cache():
    load_chunks.cache_clear()
