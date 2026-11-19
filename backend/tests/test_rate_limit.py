import asyncio
import pytest
from app.core.config import settings
from app.core.rate_limit import InMemorySlidingWindowRateLimiter


@pytest.mark.anyio
async def test_sliding_window_rate_limiter_unit():
    limiter = InMemorySlidingWindowRateLimiter(max_attempts=3, window_seconds=60)
    key = "192.168.1.100"

    # Attempts 1, 2, 3 allowed
    ok, _ = limiter.check_and_record(key)
    assert ok is True
    ok, _ = limiter.check_and_record(key)
    assert ok is True
    ok, _ = limiter.check_and_record(key)
    assert ok is True

    # 4th attempt blocked
    ok, retry_after = limiter.check_and_record(key)
    assert ok is False
    assert retry_after > 0

    # Reset allows again
    limiter.reset(key)
    ok, _ = limiter.check_and_record(key)
    assert ok is True


@pytest.mark.anyio
async def test_rate_limiter_endpoint_blocks_after_threshold(client):
    csrf_res = await client.get("/api/admin/auth/csrf")
    csrf_token = csrf_res.json()["csrf_token"]
    csrf_cookie = csrf_res.cookies.get(settings.CSRF_COOKIE_NAME)

    # 5 failed login attempts
    for _ in range(5):
        res = await client.post(
            "/api/admin/auth/login",
            json={"username": "nitesh", "password": "wrong_password"},
            headers={"X-CSRF-Token": csrf_token},
            cookies={settings.CSRF_COOKIE_NAME: csrf_cookie},
        )
        assert res.status_code == 401

    # 6th attempt must be rejected with 429
    blocked_res = await client.post(
        "/api/admin/auth/login",
        json={"username": "nitesh", "password": "wrong_password"},
        headers={"X-CSRF-Token": csrf_token},
        cookies={settings.CSRF_COOKIE_NAME: csrf_cookie},
    )
    assert blocked_res.status_code == 429
    assert "Too many failed attempts" in blocked_res.json()["error"]
    assert "Retry-After" in blocked_res.headers


@pytest.mark.anyio
async def test_concurrent_requests_handled_safely(client):
    csrf_res = await client.get("/api/admin/auth/csrf")
    csrf_token = csrf_res.json()["csrf_token"]
    csrf_cookie = csrf_res.cookies.get(settings.CSRF_COOKIE_NAME)

    async def attempt_login():
        return await client.post(
            "/api/admin/auth/login",
            json={"username": "nitesh", "password": "wrong_password"},
            headers={"X-CSRF-Token": csrf_token},
            cookies={settings.CSRF_COOKIE_NAME: csrf_cookie},
        )

    # Fire 8 concurrent failed attempts
    tasks = [attempt_login() for _ in range(8)]
    responses = await asyncio.gather(*tasks)

    # Exactly 5 should be 401, remaining 3 should be 429
    status_codes = [r.status_code for r in responses]
    assert status_codes.count(401) == 5
    assert status_codes.count(429) == 3
