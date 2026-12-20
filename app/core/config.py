from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "AI-Driven Resume Assessment System"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    debug: bool = False
    cors_origins: str = "*"

    database_url: str = "sqlite:///./resume_assessment.db"

    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""

    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""
    qdrant_collection: str = "candidate_profiles"

    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_temperature: float = 0.2
    groq_max_tokens: int = 2048
    groq_timeout_seconds: int = 60

    # Local Hugging Face embeddings via sentence-transformers (no API key required).
    embedding_provider: str = "huggingface"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_dim: int = 384

    resume_storage_path: str = "storage/resumes"
    max_resume_size_mb: int = 10
    allowed_upload_extensions: str = ".pdf"

    # Deterministic final-score weights (must sum to 1.0)
    score_weight_accuracy: float = 0.2
    score_weight_relevance: float = 0.25
    score_weight_technical: float = 0.25
    score_weight_reasoning: float = 0.15
    score_weight_completeness: float = 0.15

    @property
    def max_resume_size_bytes(self) -> int:
        return self.max_resume_size_mb * 1024 * 1024

    @property
    def allowed_extensions(self) -> list[str]:
        return [ext.strip().lower() for ext in self.allowed_upload_extensions.split(",") if ext.strip()]

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    def require_groq(self) -> None:
        if not self.groq_api_key:
            raise RuntimeError(
                "GROQ_API_KEY is not configured. Set it in .env or the environment."
            )


@lru_cache
def get_settings() -> Settings:
    return Settings()
