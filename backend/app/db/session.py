"""
DocuMind — Database Connection & Session Management

Provides SQLAlchemy engine instance, sessionmaker, and FastAPI get_db dependency.
"""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings, BASE_DIR
from app.models.db import Base

# Ensure parent directory for SQLite database file exists
db_url = settings.DATABASE_URL
if db_url.startswith("sqlite:///"):
    db_path = BASE_DIR / db_url.replace("sqlite:///./", "").replace("sqlite:///", "")
    db_path.parent.mkdir(parents=True, exist_ok=True)

# Create SQLAlchemy engine
# connect_args={"check_same_thread": False} is required for SQLite in multithreaded FastAPI
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {},
    echo=False,  # Set to True for verbose SQL logging in dev
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    """Create all database tables if they do not exist.

    Used at application startup or in test fixtures.
    """
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a database session per request.

    Yields:
        Session: Active SQLAlchemy session which automatically closes on completion.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
