import pytest
from app.core.config import settings
from app.core.security import (
    create_session_token,
    verify_session_token,
    base64url_encode,
    timing_safe_compare,
)


@pytest.mark.anyio
async def test_timing_safe_compare():
    assert timing_safe_compare("test_user", "test_user") is True
    assert timing_safe_compare("test_user", "wrong") is False
    assert timing_safe_compare("", "test_user") is False


@pytest.mark.anyio
async def test_session_token_generation_and_verification():
    token = create_session_token(settings.ADMIN_USERNAME)
    payload = verify_session_token(token)
    assert payload is not None
    assert payload["username"] == settings.ADMIN_USERNAME
    assert "sid" in payload


@pytest.mark.anyio
async def test_tampered_session_signature_rejected():
    token = create_session_token(settings.ADMIN_USERNAME)
    parts = token.split(".")
    # Tamper with signature
    tampered_sig = ("A" if parts[1][0] != "A" else "B") + parts[1][1:]
    tampered_token = f"{parts[0]}.{tampered_sig}"
    assert verify_session_token(tampered_token) is None


@pytest.mark.anyio
async def test_future_issued_session_token_rejected():
    import json
    import time
    import hmac
    import hashlib

    # Create token with iat 2 hours in the future
    future_time = int(time.time()) + 7200
    payload = {
        "username": settings.ADMIN_USERNAME,
        "iat": future_time,
        "exp": future_time + 28800,
        "sid": "test_sid",
    }
    payload_json = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    payload_b64 = base64url_encode(payload_json)
    secret = settings.SESSION_SECRET.encode("utf-8")
    sig = base64url_encode(hmac.new(secret, payload_b64.encode("ascii"), hashlib.sha256).digest())
    token = f"{payload_b64}.{sig}"

    assert verify_session_token(token) is None


@pytest.mark.anyio
async def test_login_flow(client, auth_credentials):
    # 1. Fetch CSRF token
    csrf_res = await client.get("/api/admin/auth/csrf")
    assert csrf_res.status_code == 200
    csrf_token = csrf_res.json()["csrf_token"]
    csrf_cookie = csrf_res.cookies.get(settings.CSRF_COOKIE_NAME)

    # 2. Login with valid credentials
    login_res = await client.post(
        "/api/admin/auth/login",
        json={
            "username": auth_credentials["username"],
            "password": auth_credentials["password"],
        },
        headers={"X-CSRF-Token": csrf_token},
        cookies={settings.CSRF_COOKIE_NAME: csrf_cookie},
    )
    assert login_res.status_code == 200
    data = login_res.json()
    assert data["success"] is True
    assert "csrf_token" in data
    assert settings.COOKIE_NAME in login_res.cookies

    # 3. Check /me with session cookie
    session_cookie = login_res.cookies.get(settings.COOKIE_NAME)
    me_res = await client.get(
        "/api/admin/auth/me",
        cookies={settings.COOKIE_NAME: session_cookie},
    )
    assert me_res.status_code == 200
    assert me_res.json()["authenticated"] is True
    assert me_res.json()["username"] == auth_credentials["username"]


@pytest.mark.anyio
async def test_unauthenticated_me_returns_status_cleanly(client):
    # Public visit without session cookie should cleanly report authenticated: false
    res = await client.get("/api/admin/auth/me")
    assert res.status_code == 200
    assert res.json()["authenticated"] is False
    assert res.json()["username"] is None


@pytest.mark.anyio
async def test_login_invalid_credentials_returns_exact_error(client, auth_credentials):
    csrf_res = await client.get("/api/admin/auth/csrf")
    csrf_token = csrf_res.json()["csrf_token"]
    csrf_cookie = csrf_res.cookies.get(settings.CSRF_COOKIE_NAME)

    login_res = await client.post(
        "/api/admin/auth/login",
        json={
            "username": auth_credentials["username"],
            "password": "incorrect_test_password",
        },
        headers={"X-CSRF-Token": csrf_token},
        cookies={settings.CSRF_COOKIE_NAME: csrf_cookie},
    )
    assert login_res.status_code == 401
    assert login_res.json()["error"] == "Wrong username or password."


@pytest.mark.anyio
async def test_protected_stats_endpoint(client):
    # Unauthenticated request must return 401
    unauth_res = await client.get("/api/admin/stats")
    assert unauth_res.status_code == 401

    # Authenticated request
    token = create_session_token(settings.ADMIN_USERNAME)
    auth_res = await client.get(
        "/api/admin/stats",
        cookies={settings.COOKIE_NAME: token},
    )
    assert auth_res.status_code == 200
    data = auth_res.json()
    assert data["status"] == "online"
    assert "uptime" in data
    assert "pythonVersion" in data
    assert "features" in data
    # Ensure zero secrets leaked
    assert "password" not in str(data).lower()
    assert "secret" not in str(data).lower()
