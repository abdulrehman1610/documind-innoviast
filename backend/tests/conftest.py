"""
conftest.py — Shared test fixtures for all backend tests.

Provides a single file-backed SQLite test database and a properly scoped
dependency override so that all test modules use the same engine/session.
"""

import pytest
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.db import Base
from app.db.session import get_db
from app.main import app
from app.services.vector_store import reset_vector_store

# Single file-backed test DB shared by ALL test modules
TEST_DB_PATH = Path(__file__).parent / "_test.db"
TEST_ENGINE = create_engine(
    f"sqlite:///{TEST_DB_PATH}",
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE)


def _override_get_db():
    """Dependency override: yields a session bound to the test engine."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Apply the override ONCE at import time
app.dependency_overrides[get_db] = _override_get_db


@pytest.fixture(autouse=True)
def _setup_and_teardown_db():
    """Create all tables before each test, drop them after, and clean up disk artifacts."""
    Base.metadata.create_all(bind=TEST_ENGINE)
    reset_vector_store(clear_disk=True)
    yield
    Base.metadata.drop_all(bind=TEST_ENGINE)
    reset_vector_store(clear_disk=True)
    # Remove temp test DB file
    if TEST_DB_PATH.exists():
        try:
            TEST_DB_PATH.unlink()
        except Exception:
            pass
