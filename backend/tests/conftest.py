import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.rate_limit import rate_limiter


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    """Resets the in-memory rate limiter before each test."""
    with rate_limiter._lock:
        rate_limiter._attempts.clear()


@pytest.fixture
async def client():
    """Async test client bound to FastAPI application."""
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://localhost:5173",
        headers={"origin": "http://localhost:5173"},
    ) as ac:
        yield ac
