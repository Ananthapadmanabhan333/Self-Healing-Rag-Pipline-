import os
from typing import List, Optional
from pydantic import AnyHttpUrl, BeforeValidator, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=True, extra="ignore"
    )

    PROJECT_NAME: str = "Self-Healing RAG Pipeline"
    API_V1_STR: str = "/api/v1"
    
    # Security & Auth
    SECRET_KEY: str = Field(default="SUPER_SECRET_SECURITY_KEY_FOR_ENTERPRISE_RAG_PIPELINE_12345!")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    ADMIN_INITIAL_USERNAME: str = "admin"
    ADMIN_INITIAL_EMAIL: str = "admin@enterprise.ai"
    ADMIN_INITIAL_PASSWORD: str = "EnterpriseAdminSecure2026!"
    
    # Rate Limiting
    RATE_LIMIT_QUERIES_PER_MIN: int = 60
    
    # Infrastructure: Databases & Cache
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "self_healing_rag"
    POSTGRES_PORT: int = 5432
    
    @property
    def ASYNC_DATABASE_URI(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        
    @property
    def SYNC_DATABASE_URI(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    REDIS_URL: str = "redis://localhost:6379/0"
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: Optional[str] = None
    VECTOR_DB_COLLECTION: str = "enterprise_knowledge"
    
    # LLM Settings
    OPENAI_API_KEY: Optional[str] = "mock_key"
    ANTHROPIC_API_KEY: Optional[str] = None
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    
    # Core RAG Defaults
    DEFAULT_LLM_PROVIDER: str = "openai"  # "openai", "anthropic", "ollama"
    PRIMARY_LLM_MODEL: str = "gpt-4-turbo"
    CRITIC_LLM_MODEL: str = "gpt-4"
    EMBEDDING_MODEL: str = "text-embedding-3-large"
    EMBEDDING_DIMENSION: int = 3072  # standard for text-embedding-3-large
    
    # Self-Healing Pipeline Bounds & Thresholds
    MAX_RETRIES: int = 3
    MIN_CONFIDENCE_SCORE: float = 0.85
    MAX_HALLUCINATION_SCORE: float = 0.15
    MIN_GROUNDEDNESS_SCORE: float = 0.80
    MIN_SOURCE_ALIGNMENT: float = 0.80
    
    # Reranking Setup
    RERANKER_MODEL: str = "BAAI/bge-reranker-large"
    TOP_K_RETRIEVAL: int = 10
    TOP_K_RERANKED: int = 5
    
    # Observability
    OTEL_EXPORTER_OTLP_ENDPOINT: str = "http://localhost:4317"
    OTEL_SERVICE_NAME: str = "self-healing-rag"
    PROMETHEUS_METRICS_PORT: int = 8000
    
    # LangSmith (Optional Integration)
    LANGCHAIN_TRACING_V2: str = "false"
    LANGCHAIN_ENDPOINT: str = "https://api.smith.langchain.com"
    LANGCHAIN_API_KEY: Optional[str] = None
    LANGCHAIN_PROJECT: str = "self-healing-rag-pipeline"


settings = Settings()
