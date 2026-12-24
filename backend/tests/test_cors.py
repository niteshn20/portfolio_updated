"""
Focused CORS, config-parser, middleware-ordering, and production error-header tests
against the real FastAPI middleware stack produced by create_app().
"""

import logging
from unittest.mock import AsyncMock, patch
import pytest
from httpx import AsyncClient, ASGITransport

from app.core.config import Settings
from app.core.security import (
    create_preauth_csrf_token,
    create_session_bound_csrf_token,
    create_session_token,
    verify_session_token,
)
from app.db.session import get_db
from app.main import _resolve_allowed_origins, create_app
from tests.conftest import override_get_db


PROD_FRONTEND_ORIGIN = "https://portfolio-updated.nitesh2005.workers.dev"
SECONDARY_ORIGIN = "https://portfolio-updated.pages.dev"
UNKNOWN_ORIGIN = "https://untrusted-origin.example"


def _build_prod_app(cors_origins=None, db_override=override_get_db):
    if cors_origins is None:
        cors_origins = f"{PROD_FRONTEND_ORIGIN}/, {SECONDARY_ORIGIN}"
    prod_settings = Settings(
        ENVIRONMENT="production",
        CORS_ORIGINS=cors_origins,
        STORAGE_PROVIDER="supabase",
        STORAGE_ENDPOINT_URL="https://bvhnylssgdgjqxgbamkn.supabase.co/storage/v1/s3",
        STORAGE_REGION="ap-southeast-2",
        STORAGE_ACCESS_KEY_ID="test_key_id",
        STORAGE_SECRET_ACCESS_KEY="test_secret_key",
        STORAGE_BUCKET_NAME="portfolio-media",
    )
    prod_app = create_app(prod_settings)
    prod_app.dependency_overrides[get_db] = db_override
    return prod_app


def _make_auth_material(prod_settings: Settings):
    session_token = create_session_token(prod_settings.ADMIN_USERNAME)
    payload = verify_session_token(session_token)
    csrf_token = create_session_bound_csrf_token(payload["sid"])
    cookies = {
        prod_settings.COOKIE_NAME: session_token,
        prod_settings.CSRF_COOKIE_NAME: csrf_token,
    }
    headers = {
        "Origin": PROD_FRONTEND_ORIGIN,
        "X-CSRF-Token": csrf_token,
    }
    return headers, cookies


def test_cors_origins_parsing_valid_formats_and_normalization():
    s_json = Settings(
        CORS_ORIGINS='["https://portfolio-updated.nitesh2005.workers.dev/", "https://portfolio-updated.pages.dev"]'
    )
    assert s_json.CORS_ORIGINS == [PROD_FRONTEND_ORIGIN, SECONDARY_ORIGIN]

    s_csv = Settings(
        CORS_ORIGINS=" https://portfolio-updated.nitesh2005.workers.dev/ , https://portfolio-updated.pages.dev/ "
    )
    assert s_csv.CORS_ORIGINS == [PROD_FRONTEND_ORIGIN, SECONDARY_ORIGIN]

    s_empty = Settings(CORS_ORIGINS="   ")
    assert s_empty.CORS_ORIGINS == []

    # Preserve TRUSTED_PROXIES CIDR slashes without stripping '/'
    s_proxies = Settings(TRUSTED_PROXIES='["127.0.0.1", "10.0.0.0/8"]')
    assert s_proxies.TRUSTED_PROXIES == ["127.0.0.1", "10.0.0.0/8"]


@pytest.mark.parametrize(
    "invalid_cors",
    [
        r'["https\://portfolio-updated.nitesh2005.workers.dev"]',
        '["https://portfolio-updated.nitesh2005.workers.dev",]',
        "['https://portfolio-updated.nitesh2005.workers.dev']",
        '["https://portfolio-updated.nitesh2005.workers.dev"',
        '{"origin": "https://portfolio-updated.nitesh2005.workers.dev"}',
        "123",
        "true",
        '["https://portfolio-updated.nitesh2005.workers.dev", 123]',
        "*",
        '["*"]',
        '["*/"]',
        "*/",
        ["https://portfolio-updated.nitesh2005.workers.dev", "*"],
    ],
)
def test_cors_origins_parsing_rejects_malformed_json_invalid_types_and_wildcards(invalid_cors):
    with pytest.raises(ValueError):
        Settings(CORS_ORIGINS=invalid_cors)


def test_resolve_allowed_origins_filters_mutated_wildcard_and_environment_whitespace():
    s = Settings(ENVIRONMENT=" production ", CORS_ORIGINS=[PROD_FRONTEND_ORIGIN])
    assert s.is_production is True
    s.CORS_ORIGINS = ["*", "*/", f" {PROD_FRONTEND_ORIGIN}/ "]
    assert _resolve_allowed_origins(s) == [PROD_FRONTEND_ORIGIN]


@pytest.mark.anyio
async def test_options_preflight_allows_production_frontend_origin():
    prod_app = _build_prod_app()
    transport = ASGITransport(app=prod_app)
    async with AsyncClient(transport=transport, base_url="https://api.test") as ac:
        res = await ac.options(
            "/api/admin/cms/media/upload",
            headers={
                "Origin": PROD_FRONTEND_ORIGIN,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type, x-csrf-token",
            },
        )
        assert res.status_code == 200
        assert res.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
        assert res.headers.get("access-control-allow-credentials") == "true"
        assert "POST" in res.headers.get("access-control-allow-methods", "")
        allowed_headers = res.headers.get("access-control-allow-headers", "").lower()
        assert "x-csrf-token" in allowed_headers

        # Secondary preserved origin must also succeed
        res_secondary = await ac.options(
            "/api/admin/cms/media/upload",
            headers={
                "Origin": SECONDARY_ORIGIN,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        assert res_secondary.status_code == 200
        assert res_secondary.headers.get("access-control-allow-origin") == SECONDARY_ORIGIN


@pytest.mark.anyio
async def test_options_preflight_rejects_unknown_and_localhost_in_production():
    prod_app = _build_prod_app()
    transport = ASGITransport(app=prod_app)
    spoofed_origin = f"{PROD_FRONTEND_ORIGIN}.evil.example"
    async with AsyncClient(transport=transport, base_url="https://api.test") as ac:
        for disallowed in (UNKNOWN_ORIGIN, spoofed_origin, "http://localhost:5173"):
            res = await ac.options(
                "/api/admin/cms/media/upload",
                headers={
                    "Origin": disallowed,
                    "Access-Control-Request-Method": "POST",
                    "Access-Control-Request-Headers": "content-type, x-csrf-token",
                },
            )
            assert res.status_code == 400
            assert "access-control-allow-origin" not in res.headers


@pytest.mark.anyio
async def test_post_media_upload_success_has_cors_headers():
    prod_app = _build_prod_app()
    s = Settings(ENVIRONMENT="production")
    headers, cookies = _make_auth_material(s)
    png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32

    mocked_result = {
        "url": "https://bvhnylssgdgjqxgbamkn.supabase.co/storage/v1/object/public/portfolio-media/projects/thumb_abc123.png",
        "filename": "thumb_abc123.png",
        "content_type": "image/png",
        "size_bytes": len(png_bytes),
        "storage_provider": "supabase",
    }

    transport = ASGITransport(app=prod_app)
    with patch("app.api.v1.endpoints.cms.storage_service.upload_asset", new=AsyncMock(return_value=mocked_result)):
        async with AsyncClient(transport=transport, base_url="https://api.test") as ac:
            ac.cookies.update(cookies)
            files = {"file": ("thumb.png", png_bytes, "image/png")}
            res = await ac.post(
                "/api/admin/cms/media/upload",
                files=files,
                data={"folder": "projects"},
                headers=headers,
            )
            assert res.status_code == 201
            assert res.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
            assert res.headers.get("access-control-allow-credentials") == "true"
            assert res.json()["url"] == mocked_result["url"]


@pytest.mark.anyio
async def test_route_level_auth_401_preserves_cors_for_allowed_and_omits_for_unknown():
    prod_app = _build_prod_app()
    transport = ASGITransport(app=prod_app)
    async with AsyncClient(transport=transport, base_url="https://api.test") as ac:
        res_allowed = await ac.get(
            "/api/admin/cms/overview",
            headers={"Origin": PROD_FRONTEND_ORIGIN},
        )
        assert res_allowed.status_code == 401
        assert res_allowed.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
        assert res_allowed.headers.get("access-control-allow-credentials") == "true"

        # Tampered session cookie on GET route-level auth dependency
        ac.cookies.set("admin_session", "tampered.invalid.token")
        res_tampered = await ac.get(
            "/api/admin/cms/overview",
            headers={"Origin": PROD_FRONTEND_ORIGIN},
        )
        assert res_tampered.status_code == 401
        assert res_tampered.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
        ac.cookies.clear()

        res_unknown = await ac.get(
            "/api/admin/cms/overview",
            headers={"Origin": UNKNOWN_ORIGIN},
        )
        assert res_unknown.status_code == 401
        assert "access-control-allow-origin" not in res_unknown.headers


@pytest.mark.anyio
async def test_post_media_upload_csrf_mismatch_and_auth_rejection_preserve_cors():
    prod_app = _build_prod_app()
    s = Settings(ENVIRONMENT="production")
    headers, cookies = _make_auth_material(s)
    transport = ASGITransport(app=prod_app)

    async with AsyncClient(transport=transport, base_url="https://api.test") as ac:
        files = {"file": ("thumb.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 16, "image/png")}

        # 1. Missing CSRF token from allowed origin -> 403 WITH CORS headers
        res_missing_csrf = await ac.post(
            "/api/admin/cms/media/upload",
            files=files,
            headers={"Origin": PROD_FRONTEND_ORIGIN},
        )
        assert res_missing_csrf.status_code == 403
        assert res_missing_csrf.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
        assert res_missing_csrf.headers.get("access-control-allow-credentials") == "true"

        # 2. CSRF token mismatch with active session from allowed origin -> 403 WITH CORS headers
        ac.cookies.update(cookies)
        res_mismatch_csrf = await ac.post(
            "/api/admin/cms/media/upload",
            files=files,
            headers={"Origin": PROD_FRONTEND_ORIGIN, "X-CSRF-Token": "wrong-csrf-token"},
        )
        assert res_mismatch_csrf.status_code == 403
        assert "Token mismatch" in res_mismatch_csrf.json()["error"]
        assert res_mismatch_csrf.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
        assert res_mismatch_csrf.headers.get("access-control-allow-credentials") == "true"

        # 3. Invalid/expired session in CSRFMiddleware from allowed origin -> 401 WITH CORS headers
        ac.cookies.clear()
        preauth_csrf = create_preauth_csrf_token()
        ac.cookies.set(s.CSRF_COOKIE_NAME, preauth_csrf)
        res_unauth_csrf = await ac.post(
            "/api/admin/cms/media/upload",
            files=files,
            headers={"Origin": PROD_FRONTEND_ORIGIN, "X-CSRF-Token": preauth_csrf},
        )
        assert res_unauth_csrf.status_code == 401
        assert res_unauth_csrf.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
        assert res_unauth_csrf.headers.get("access-control-allow-credentials") == "true"

        # 4. Unknown origin -> 403 WITHOUT Access-Control-Allow-Origin
        res_unknown = await ac.post(
            "/api/admin/cms/media/upload",
            files=files,
            headers={"Origin": UNKNOWN_ORIGIN, "X-CSRF-Token": preauth_csrf},
        )
        assert res_unknown.status_code == 403
        assert "access-control-allow-origin" not in res_unknown.headers


@pytest.mark.anyio
async def test_post_media_upload_application_and_oversized_errors_preserve_cors():
    prod_app = _build_prod_app()
    s = Settings(ENVIRONMENT="production")
    headers, cookies = _make_auth_material(s)
    transport = ASGITransport(app=prod_app)

    async with AsyncClient(transport=transport, base_url="https://api.test") as ac:
        ac.cookies.update(cookies)

        # 1. Invalid file content -> 400 WITH CORS headers
        fake_png = b"MZ\x90\x00" + b"\x00" * 32
        res_bad_file = await ac.post(
            "/api/admin/cms/media/upload",
            files={"file": ("bad.png", fake_png, "image/png")},
            data={"folder": "projects"},
            headers=headers,
        )
        assert res_bad_file.status_code == 400
        assert res_bad_file.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
        assert res_bad_file.headers.get("access-control-allow-credentials") == "true"

        # 2. Oversized file (> 5 MB) -> 413 WITH CORS headers
        oversized_bytes = b"\x89PNG\r\n\x1a\n" + b"X" * (5 * 1024 * 1024 + 100)
        res_oversized = await ac.post(
            "/api/admin/cms/media/upload",
            files={"file": ("huge.png", oversized_bytes, "image/png")},
            data={"folder": "projects"},
            headers=headers,
        )
        assert res_oversized.status_code == 413
        assert res_oversized.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
        assert res_oversized.headers.get("access-control-allow-credentials") == "true"


@pytest.mark.anyio
async def test_get_db_failure_returns_sanitized_500_with_cors_and_safe_logging(caplog):
    secret_db_uri = "postgresql://postgres:SuperSecretDbPassword99@db.example.com:5432/postgres"

    def broken_get_db():
        raise RuntimeError(f"connection failed for {secret_db_uri}")

    prod_app = _build_prod_app(db_override=broken_get_db)
    transport = ASGITransport(app=prod_app)

    with caplog.at_level(logging.ERROR, logger="app.error"):
        async with AsyncClient(transport=transport, base_url="https://api.test") as ac:
            res = await ac.get(
                "/api/portfolio/content?token=secret_query_value",
                headers={"Origin": PROD_FRONTEND_ORIGIN},
            )
            assert res.status_code == 500
            assert res.json() == {"error": "An internal server error occurred."}
            assert res.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
            assert res.headers.get("access-control-allow-credentials") == "true"

            # Unknown origin must still receive 500 without Access-Control-Allow-Origin
            res_unknown = await ac.get(
                "/api/portfolio/content",
                headers={"Origin": UNKNOWN_ORIGIN},
            )
            assert res_unknown.status_code == 500
            assert "access-control-allow-origin" not in res_unknown.headers

    log_output = "\n".join(rec.getMessage() for rec in caplog.records)
    assert all(rec.exc_info is None for rec in caplog.records)
    assert "method=GET" in log_output
    assert "path=/api/portfolio/content" in log_output
    assert "exception_class=RuntimeError" in log_output
    assert "secret_query_value" not in log_output
    assert "SuperSecretDbPassword99" not in log_output
    assert secret_db_uri not in log_output


@pytest.mark.anyio
async def test_unhandled_upload_exception_returns_sanitized_500_with_cors(caplog):
    prod_app = _build_prod_app()
    s = Settings(ENVIRONMENT="production")
    headers, cookies = _make_auth_material(s)
    transport = ASGITransport(app=prod_app)

    with caplog.at_level(logging.ERROR, logger="app.error"):
        with patch(
            "app.api.v1.endpoints.cms.storage_service.upload_asset",
            new=AsyncMock(side_effect=OSError("secret-s3-key-leak-check")),
        ):
            async with AsyncClient(transport=transport, base_url="https://api.test") as ac:
                ac.cookies.update(cookies)
                res_unhandled = await ac.post(
                    "/api/admin/cms/media/upload",
                    files={"file": ("thumb.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 32, "image/png")},
                    data={"folder": "projects"},
                    headers=headers,
                )
                assert res_unhandled.status_code == 500
                assert res_unhandled.json() == {"error": "An internal server error occurred."}
                assert res_unhandled.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
                assert res_unhandled.headers.get("access-control-allow-credentials") == "true"

    log_output = "\n".join(rec.getMessage() for rec in caplog.records)
    assert "method=POST" in log_output
    assert "path=/api/admin/cms/media/upload" in log_output
    assert "exception_class=OSError" in log_output
    assert "secret-s3-key-leak-check" not in log_output


@pytest.mark.anyio
async def test_patch_preflight_and_csrf_behavior_in_production():
    prod_app = _build_prod_app()
    transport = ASGITransport(app=prod_app)
    inquiry_read_path = "/api/admin/inquiries/00000000-0000-0000-0000-000000000001/read"

    async with AsyncClient(transport=transport, base_url="https://api.test") as ac:
        # 1. Allowed production origin PATCH preflight succeeds
        res_preflight = await ac.options(
            inquiry_read_path,
            headers={
                "Origin": PROD_FRONTEND_ORIGIN,
                "Access-Control-Request-Method": "PATCH",
                "Access-Control-Request-Headers": "content-type, x-csrf-token",
            },
        )
        assert res_preflight.status_code == 200
        assert res_preflight.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
        assert res_preflight.headers.get("access-control-allow-credentials") == "true"
        assert "PATCH" in res_preflight.headers.get("access-control-allow-methods", "")

        # 2. Unknown origin PATCH preflight is rejected
        res_unknown_preflight = await ac.options(
            inquiry_read_path,
            headers={
                "Origin": UNKNOWN_ORIGIN,
                "Access-Control-Request-Method": "PATCH",
                "Access-Control-Request-Headers": "content-type, x-csrf-token",
            },
        )
        assert res_unknown_preflight.status_code == 400
        assert "access-control-allow-origin" not in res_unknown_preflight.headers

        # 3. PATCH without CSRF token is still rejected by CSRFMiddleware while preserving CORS headers
        res_patch_no_csrf = await ac.patch(
            inquiry_read_path,
            headers={"Origin": PROD_FRONTEND_ORIGIN},
        )
        assert res_patch_no_csrf.status_code == 403
        assert "Missing CSRF token" in res_patch_no_csrf.json()["error"]
        assert res_patch_no_csrf.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
        assert res_patch_no_csrf.headers.get("access-control-allow-credentials") == "true"


@pytest.mark.anyio
async def test_upload_runtime_error_sanitized_with_cors_and_safe_logging(caplog):
    prod_app = _build_prod_app()
    s = Settings(ENVIRONMENT="production")
    headers, cookies = _make_auth_material(s)
    transport = ASGITransport(app=prod_app)
    sensitive_msg = "FATAL: provider=supabase bucket=portfolio-media path=/var/app/secret_token_123"

    with caplog.at_level(logging.ERROR, logger="app.error"):
        with patch(
            "app.api.v1.endpoints.cms.storage_service.upload_asset",
            new=AsyncMock(side_effect=RuntimeError(sensitive_msg)),
        ):
            async with AsyncClient(transport=transport, base_url="https://api.test") as ac:
                ac.cookies.update(cookies)
                res = await ac.post(
                    "/api/admin/cms/media/upload",
                    files={"file": ("thumb.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 32, "image/png")},
                    data={"folder": "projects"},
                    headers=headers,
                )
                assert res.status_code == 500
                body = res.json()
                assert body["detail"] == "Media upload failed due to an internal storage error."
                assert "supabase" not in str(body).lower()
                assert "portfolio-media" not in str(body).lower()
                assert "secret_token_123" not in str(body)
                assert res.headers.get("access-control-allow-origin") == PROD_FRONTEND_ORIGIN
                assert res.headers.get("access-control-allow-credentials") == "true"

    log_output = "\n".join(rec.getMessage() for rec in caplog.records)
    assert all(rec.exc_info is None for rec in caplog.records)
    assert "path=/api/admin/cms/media/upload" in log_output
    assert "exception_class=RuntimeError" in log_output
    assert "secret_token_123" not in log_output
    assert "portfolio-media" not in log_output
