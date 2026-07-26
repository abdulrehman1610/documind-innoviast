"""
DocuMind — Application Configuration

Centralized settings management using pydantic-settings.
Loads variables from system environment and backend/.env file.
"""

from pathlib import Path
from typing import List, Union

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Base directory (backend/ folder)
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment or .env file."""

    # --- Required ---
    GROQ_API_KEY: str = Field(
        default="",
        description="API key for Groq LLM service",
    )

    # --- CORS ---
    CORS_ORIGINS: Union[str, List[str]] = Field(
        default=["http://localhost:5173", "http://127.0.0.1:5173"],
        description="Allowed origins for CORS (comma-separated string or list)",
    )

    # --- Database ---
    DATABASE_URL: str = Field(
        default="sqlite:///./data/documind.db",
        description="Database connection URL",
    )

    # --- Vector Store & Persistence ---
    FAISS_INDEX_PATH: Path = Field(
        default=BASE_DIR / "data" / "faiss_index",
        description="Directory path for FAISS index persistence",
    )

    # --- Embedding Model ---
    EMBEDDING_MODEL_NAME: str = Field(
        default="all-MiniLM-L6-v2",
        description="HuggingFace model name for local embeddings",
    )

    # --- RAG Tuning Parameters ---
    CHUNK_SIZE: int = Field(
        default=500,
        gt=0,
        description="Token/character chunk size for document splitting",
    )
    CHUNK_OVERLAP: int = Field(
        default=50,
        ge=0,
        description="Overlap between consecutive chunks",
    )
    TOP_K: int = Field(
        default=5,
        gt=0,
        description="Number of top context chunks to retrieve",
    )
    SIMILARITY_THRESHOLD: float = Field(
        default=0.35,
        ge=0.0,
        le=1.0,
        description="Minimum cosine similarity score required for grounding; below this triggers fallback",
    )

    # --- Groq Model Choice ---
    GROQ_MODEL: str = Field(
        default="llama-3.1-8b-instant",
        description="Groq model ID for answer generation",
    )

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        """Convert comma-separated CORS_ORIGINS string into a list of origins."""
        if isinstance(v, str):
            # If string contains comma or single URL, split it
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v


# Instantiate singleton settings
settings = Settings()
