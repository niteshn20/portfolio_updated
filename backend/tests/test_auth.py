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


@pytest.mark.anyio
async def test_production_rejects_default_password_fallback_when_db_user_missing(client, monkeypatch):
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")

    csrf_res = await client.get("/api/admin/auth/csrf")
    csrf_token = csrf_res.json()["csrf_token"]
    csrf_cookie = csrf_res.cookies.get(settings.CSRF_COOKIE_NAME)

    login_res = await client.post(
        "/api/admin/auth/login",
        json={"username": "missing_nonexistent_admin", "password": settings.ADMIN_PASSWORD},
        headers={"X-CSRF-Token": csrf_token},
        cookies={settings.CSRF_COOKIE_NAME: csrf_cookie},
    )
    assert login_res.status_code == 401
    assert login_res.json()["error"] == "Wrong username or password."


@pytest.mark.anyio
async def test_production_rejects_default_password_fallback_when_db_raises(monkeypatch):
    from httpx import AsyncClient, ASGITransport
    from app.main import app
    from app.db.session import get_db

    class BrokenSession:
        def query(self, *_args, **_kwargs):
            raise RuntimeError("simulated DB failure")

    def broken_db():
        yield BrokenSession()

    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = broken_db
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://localhost:5173",
            headers={"origin": "http://localhost:5173"},
        ) as ac:
            csrf_res = await ac.get("/api/admin/auth/csrf")
            csrf_token = csrf_res.json()["csrf_token"]
            csrf_cookie = csrf_res.cookies.get(settings.CSRF_COOKIE_NAME)

            login_res = await ac.post(
                "/api/admin/auth/login",
                json={"username": settings.ADMIN_USERNAME, "password": settings.ADMIN_PASSWORD},
                headers={"X-CSRF-Token": csrf_token},
                cookies={settings.CSRF_COOKIE_NAME: csrf_cookie},
            )
            assert login_res.status_code == 401
            assert login_res.json()["error"] == "Wrong username or password."
    finally:
        if previous_override is not None:
            app.dependency_overrides[get_db] = previous_override
        else:
            app.dependency_overrides.pop(get_db, None)


@pytest.mark.anyio
async def test_production_rejects_default_password_when_db_password_differs(client, monkeypatch, db):
    from app.models.portfolio import AdminUser
    from app.core.security import hash_password

    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    admin_user = db.query(AdminUser).filter(AdminUser.username == settings.ADMIN_USERNAME).first()
    assert admin_user is not None
    original_hash = admin_user.password_hash
    real_prod_pw = "ProdStrongArgon2Password!2026"
    admin_user.password_hash = hash_password(real_prod_pw)
    db.commit()

    try:
        csrf_res = await client.get("/api/admin/auth/csrf")
        csrf_token = csrf_res.json()["csrf_token"]
        csrf_cookie = csrf_res.cookies.get(settings.CSRF_COOKIE_NAME)

        # Hardcoded fallback password must fail in production
        bad_res = await client.post(
            "/api/admin/auth/login",
            json={"username": settings.ADMIN_USERNAME, "password": settings.ADMIN_PASSWORD},
            headers={"X-CSRF-Token": csrf_token},
            cookies={settings.CSRF_COOKIE_NAME: csrf_cookie},
        )
        assert bad_res.status_code == 401

        # Actual Argon2id DB-backed admin must succeed in production
        csrf_res2 = await client.get("/api/admin/auth/csrf")
        csrf_token2 = csrf_res2.json()["csrf_token"]
        csrf_cookie2 = csrf_res2.cookies.get(settings.CSRF_COOKIE_NAME)
        good_res = await client.post(
            "/api/admin/auth/login",
            json={"username": settings.ADMIN_USERNAME, "password": real_prod_pw},
            headers={"X-CSRF-Token": csrf_token2},
            cookies={settings.CSRF_COOKIE_NAME: csrf_cookie2},
        )
        assert good_res.status_code == 200
        assert good_res.json()["success"] is True
    finally:
        admin_user.password_hash = original_hash
        db.commit()


@pytest.mark.anyio
async def test_development_preserves_env_password_fallback(client, monkeypatch, db):
    from app.models.portfolio import AdminUser
    from app.core.security import hash_password

    monkeypatch.setattr(settings, "ENVIRONMENT", "development")
    admin_user = db.query(AdminUser).filter(AdminUser.username == settings.ADMIN_USERNAME).first()
    assert admin_user is not None
    original_hash = admin_user.password_hash
    admin_user.password_hash = hash_password("DifferentDbOnlyPassword!2026")
    db.commit()

    try:
        csrf_res = await client.get("/api/admin/auth/csrf")
        csrf_token = csrf_res.json()["csrf_token"]
        csrf_cookie = csrf_res.cookies.get(settings.CSRF_COOKIE_NAME)

        dev_res = await client.post(
            "/api/admin/auth/login",
            json={"username": settings.ADMIN_USERNAME, "password": settings.ADMIN_PASSWORD},
            headers={"X-CSRF-Token": csrf_token},
            cookies={settings.CSRF_COOKIE_NAME: csrf_cookie},
        )
        assert dev_res.status_code == 200
        assert dev_res.json()["success"] is True
    finally:
        admin_user.password_hash = original_hash
        db.commit()


def test_validate_production_security_secret_rules():
    import secrets
    from app.core.config import Settings, DEFAULT_SESSION_SECRET

    # Development allows default secret
    dev_settings = Settings(ENVIRONMENT="development")
    dev_settings.validate_production_security()

    # Production rejects default secret
    prod_default = Settings(ENVIRONMENT="production", SESSION_SECRET=DEFAULT_SESSION_SECRET)
    with pytest.raises(ValueError, match="default or placeholder"):
        prod_default.validate_production_security()

    # Production rejects placeholder from .env.example
    prod_placeholder = Settings(
        ENVIRONMENT="production",
        SESSION_SECRET="generate_at_least_32_characters_random_hex_string",
    )
    with pytest.raises(ValueError, match="default or placeholder"):
        prod_placeholder.validate_production_security()

    # Production rejects low-entropy / repeated secret
    prod_weak = Settings(ENVIRONMENT="production", SESSION_SECRET="a" * 32)
    with pytest.raises(ValueError, match="insufficiently strong"):
        prod_weak.validate_production_security()

    # Production rejects short mutated secret
    prod_weak.SESSION_SECRET = "short"
    with pytest.raises(ValueError, match="at least 32 characters"):
        prod_weak.validate_production_security()

    # Production accepts generated strong secret
    prod_valid = Settings(ENVIRONMENT="production", SESSION_SECRET=secrets.token_hex(32))
    prod_valid.validate_production_security()


@pytest.mark.anyio
async def test_startup_lifespan_fails_closed_on_invalid_production_secret():
    from app.core.config import Settings, DEFAULT_SESSION_SECRET
    from app.main import create_app

    bad_app = create_app(
        Settings(
            ENVIRONMENT="production",
            SESSION_SECRET=DEFAULT_SESSION_SECRET,
        )
    )
    with pytest.raises(ValueError, match="SESSION_SECRET"):
        async with bad_app.router.lifespan_context(bad_app):
            pass
