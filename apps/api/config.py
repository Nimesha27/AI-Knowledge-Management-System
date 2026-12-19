from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Data / retrieval
    data_path: str = "data/chunks_with_embeddings.json"
    embedding_model: str = "all-MiniLM-L6-v2"
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    # Ollama / LLM
    ollama_url: str = "http://localhost:11434/api/generate"
    ollama_model: str = "llama3.2:3b"

    # Search settings
    min_score: float = 0.45
    max_candidates: int = 20
    max_context_chunks: int = 8
    max_context_chars: int = 1200

    # Auth / JWT
    jwt_secret_key: str = "change-this-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
