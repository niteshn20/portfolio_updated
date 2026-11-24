import os
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.config import settings
from app.core.rate_limit import rate_limiter, contact_rate_limiter
from app.db.session import get_db
import app.db.session as session_module
from tests.safety import validate_test_database_safety, TestDatabaseSafetyError

# Singleton test engine and sessionmaker state
_test_engine = None
_TestSessionLocal = None
_safety_checked = False


def get_test_session():
    """
    Returns an isolated session connected strictly to the test database.
    Executes fail-closed safety checks before creating any connection.
    """
    global _test_engine, _TestSessionLocal, _safety_checked

    test_url = settings.TEST_DATABASE_URL or os.environ.get("TEST_DATABASE_URL")
    app_url = settings.DATABASE_URL

    if not _safety_checked:
        validate_test_database_safety(test_url, app_url, settings.is_production)
        _safety_checked = True

    if _TestSessionLocal is None:
        url = test_url.strip()
        if url.startswith("postgresql://") and not url.startswith("postgresql+psycopg://"):
            url = url.replace("postgresql://", "postgresql+psycopg://", 1)
        _test_engine = create_engine(
            url,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10,
        )
        _TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_test_engine)

    return _TestSessionLocal()


class SafeTestSessionLocalProxy:
    """Proxy object replacing session_module.SessionLocal in test context."""
    def __call__(self, *args, **kwargs):
        return get_test_session()

    def __getattr__(self, name):
        session = get_test_session()
        return getattr(session, name)


# Intercept any direct imports of SessionLocal across tests
session_module.SessionLocal = SafeTestSessionLocalProxy()


def override_get_db():
    """FastAPI dependency override ensuring all API requests use the test database."""
    db = get_test_session()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def auth_credentials(monkeypatch):
    """
    Dedicated test fixture providing configured administrator credentials for tests.
    If TEST_ADMIN_USERNAME / TEST_ADMIN_PASSWORD are provided in the environment,
    they dynamically override settings for the test duration.
    Otherwise, safely falls back to settings.ADMIN_USERNAME and settings.ADMIN_PASSWORD.
    """
    username = os.environ.get("TEST_ADMIN_USERNAME") or settings.ADMIN_USERNAME
    password = os.environ.get("TEST_ADMIN_PASSWORD") or settings.ADMIN_PASSWORD

    if username != settings.ADMIN_USERNAME:
        monkeypatch.setattr(settings, "ADMIN_USERNAME", username)
    if password != settings.ADMIN_PASSWORD:
        monkeypatch.setattr(settings, "ADMIN_PASSWORD", password)

    return {
        "username": username,
        "password": password,
    }


@pytest.fixture(scope="session", autouse=True)
def seed_test_database():
    """Seeds the test database with initial baseline content if empty."""
    from app.db.seed import seed_database
    seed_database()


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    """Resets the in-memory rate limiters before each test."""
    with rate_limiter._lock:
        rate_limiter._attempts.clear()
    with contact_rate_limiter._lock:
        contact_rate_limiter._attempts.clear()


@pytest.fixture
def db():
    """Direct database fixture for tests requiring a database session."""
    session = get_test_session()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
async def client():
    """Async test client bound to FastAPI application with overridden test DB."""
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://localhost:5173",
        headers={"origin": "http://localhost:5173"},
    ) as ac:
        yield ac
