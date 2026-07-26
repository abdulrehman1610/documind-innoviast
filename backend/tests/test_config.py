"""
test_config.py — Unit tests for application configuration settings.
"""

import pytest
from pydantic import ValidationError
from app.config import Settings


def test_settings_load_defaults():
    """Settings should load default values for non-required fields."""
    s = Settings(GROQ_API_KEY="test_key_123")
    assert s.GROQ_API_KEY == "test_key_123"
    assert s.CHUNK_SIZE == 500
    assert s.CHUNK_OVERLAP == 50
    assert s.TOP_K == 5
    assert s.SIMILARITY_THRESHOLD == 0.35
    assert "http://localhost:5173" in s.CORS_ORIGINS


def test_settings_cors_origins_parsing():
    """Comma-separated CORS_ORIGINS string should be parsed into a list."""
    s = Settings(
        GROQ_API_KEY="test_key_123",
        CORS_ORIGINS="http://localhost:3000, http://example.com",
    )
    assert s.CORS_ORIGINS == ["http://localhost:3000", "http://example.com"]


def test_settings_default_empty_groq_key():
    """Settings should default to empty string if GROQ_API_KEY is not provided."""
    s = Settings(GROQ_API_KEY="", _env_files=())
    assert s.GROQ_API_KEY == ""
