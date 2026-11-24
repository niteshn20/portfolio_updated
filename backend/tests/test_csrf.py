import pytest
from app.core.config import settings
from app.core.security import (
    create_session_token,
    verify_session_token,
    create_session_bound_csrf_token,
)


@pytest.mark.anyio
async def test_untrusted_origin_rejected(client, auth_credentials):
    csrf_res = await client.get("/api/admin/auth/csrf")
    csrf_token = csrf_res.json()["csrf_token"]
    csrf_cookie = csrf_res.cookies.get(settings.CSRF_COOKIE_NAME)

    # Untrusted origin in POST request
    login_res = await client.post(
        "/api/admin/auth/login",
        json={
            "username": auth_credentials["username"],
            "password": auth_credentials["password"],
        },
        headers={
            "X-CSRF-Token": csrf_token,
            "origin": "https://malicious-attacker.com",
        },
        cookies={settings.CSRF_COOKIE_NAME: csrf_cookie},
    )
    assert login_res.status_code == 403
    assert "Untrusted origin" in login_res.json()["error"]


@pytest.mark.anyio
async def test_csrf_token_mismatch_rejected(client, auth_credentials):
    csrf_res = await client.get("/api/admin/auth/csrf")
    csrf_token = csrf_res.json()["csrf_token"]

    login_res = await client.post(
        "/api/admin/auth/login",
        json={
            "username": auth_credentials["username"],
            "password": auth_credentials["password"],
        },
        headers={"X-CSRF-Token": csrf_token},
        cookies={settings.CSRF_COOKIE_NAME: "tampered_or_different_cookie"},
    )
    assert login_res.status_code == 403


@pytest.mark.anyio
async def test_csrf_token_from_another_session_rejected(client):
    # Create two distinct sessions
    session_a = create_session_token(settings.ADMIN_USERNAME)
    payload_a = verify_session_token(session_a)
    csrf_a = create_session_bound_csrf_token(payload_a["sid"])

    session_b = create_session_token(settings.ADMIN_USERNAME)

    # Try to perform state-changing logout using session B with session A's CSRF token
    logout_res = await client.post(
        "/api/admin/auth/logout",
        headers={"X-CSRF-Token": csrf_a},
        cookies={
            settings.COOKIE_NAME: session_b,
            settings.CSRF_COOKIE_NAME: csrf_a,
        },
    )
    assert logout_res.status_code == 403
    assert "Token not bound to active session" in logout_res.json()["error"]


@pytest.mark.anyio
async def test_csrf_token_rotation_after_login(client, auth_credentials):
    # Pre-auth token
    csrf_res = await client.get("/api/admin/auth/csrf")
    preauth_token = csrf_res.json()["csrf_token"]

    login_res = await client.post(
        "/api/admin/auth/login",
        json={
            "username": auth_credentials["username"],
            "password": auth_credentials["password"],
        },
        headers={"X-CSRF-Token": preauth_token},
        cookies={settings.CSRF_COOKIE_NAME: preauth_token},
    )
    assert login_res.status_code == 200
    rotated_csrf = login_res.json()["csrf_token"]
    assert rotated_csrf != preauth_token
    assert rotated_csrf.startswith("auth.")


@pytest.mark.anyio
async def test_csrf_token_invalidated_after_logout(client):
    token = create_session_token(settings.ADMIN_USERNAME)
    payload = verify_session_token(token)
    csrf_token = create_session_bound_csrf_token(payload["sid"])

    logout_res = await client.post(
        "/api/admin/auth/logout",
        headers={"X-CSRF-Token": csrf_token},
        cookies={
            settings.COOKIE_NAME: token,
            settings.CSRF_COOKIE_NAME: csrf_token,
        },
    )
    assert logout_res.status_code == 200
    # Both cookies must be deleted
    assert logout_res.cookies.get(settings.COOKIE_NAME) is None or logout_res.cookies.get(settings.COOKIE_NAME) == ""
    assert logout_res.cookies.get(settings.CSRF_COOKIE_NAME) is None or logout_res.cookies.get(settings.CSRF_COOKIE_NAME) == ""
