import io
import uuid
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.security import (
    create_session_token,
    verify_session_token,
    create_session_bound_csrf_token,
)
from app.core.config import settings


@pytest.fixture
def auth_headers_and_cookies():
    session_token = create_session_token(settings.ADMIN_USERNAME)
    payload = verify_session_token(session_token)
    csrf_token = create_session_bound_csrf_token(payload["sid"])
    cookies = {
        settings.COOKIE_NAME: session_token,
        settings.CSRF_COOKIE_NAME: csrf_token,
    }
    headers = {
        "X-CSRF-Token": csrf_token,
        "Origin": "http://localhost:5173",
    }
    return headers, cookies


@pytest.mark.anyio
async def test_upload_unauthorized():
    transport = ASGITransport(app=app)
    # Generate valid pre-auth or CSRF token so CSRF middleware passes to dependency
    from app.core.security import create_preauth_csrf_token
    csrf_token = create_preauth_csrf_token()
    cookies = {settings.CSRF_COOKIE_NAME: csrf_token}
    headers = {"X-CSRF-Token": csrf_token, "Origin": "http://localhost:5173"}
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("test.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 20, "image/png")}
        res = await ac.post("/api/admin/cms/media/upload", files=files, headers=headers)
        assert res.status_code == 401


@pytest.mark.anyio
async def test_upload_missing_csrf():
    session_token = create_session_token(settings.ADMIN_USERNAME)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        files = {"file": ("test.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 20, "image/png")}
        ac.cookies.set(settings.COOKIE_NAME, session_token)
        res = await ac.post("/api/admin/cms/media/upload", files=files)
        assert res.status_code == 403


@pytest.mark.anyio
async def test_upload_valid_png(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("sample-chart.png", png_bytes, "image/png")}
        data = {"folder": "projects"}
        res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert res.status_code == 201
        payload = res.json()
        assert "url" in payload
        assert payload["content_type"] == "image/png"
        assert payload["size_bytes"] == len(png_bytes)
        assert payload["storage_provider"] in ("local_dev", "r2")
        assert payload["url"].startswith("/images/uploads/projects/") or "r2" in payload["url"]


@pytest.mark.anyio
async def test_upload_valid_svg(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    svg_text = '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"><circle cx="50" cy="50" r="40" stroke="green" fill="yellow" /></svg>'
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("clean-vector.svg", svg_text.encode("utf-8"), "image/svg+xml")}
        data = {"folder": "profile"}
        res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert res.status_code == 201
        payload = res.json()
        assert payload["content_type"] == "image/svg+xml"


@pytest.mark.anyio
async def test_reject_svg_with_script_tag(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    malicious_svg = '<svg xmlns="http://www.w3.org/2000/svg"><script>alert("xss")</script><rect width="50" height="50"/></svg>'
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("malicious.svg", malicious_svg.encode("utf-8"), "image/svg+xml")}
        data = {"folder": "projects"}
        res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert res.status_code == 400
        assert "Unsafe element '<script>'" in res.json()["detail"]


@pytest.mark.anyio
async def test_reject_svg_with_event_handler(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    malicious_svg = '<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"><circle cx="10" cy="10" r="5"/></svg>'
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("onload-xss.svg", malicious_svg.encode("utf-8"), "image/svg+xml")}
        data = {"folder": "projects"}
        res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert res.status_code == 400
        assert "Event handler attribute 'onload' is forbidden" in res.json()["detail"]


@pytest.mark.anyio
async def test_reject_svg_with_foreign_object(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    malicious_svg = '<svg xmlns="http://www.w3.org/2000/svg"><foreignObject width="100" height="100"><iframe src="https://evil.com"></iframe></foreignObject></svg>'
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("foreign.svg", malicious_svg.encode("utf-8"), "image/svg+xml")}
        data = {"folder": "settings"}
        res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert res.status_code == 400
        assert "Unsafe element '<foreignobject>'" in res.json()["detail"]


@pytest.mark.anyio
async def test_reject_svg_with_css_url(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    malicious_svg = '<svg xmlns="http://www.w3.org/2000/svg"><circle cx="10" cy="10" r="5" style="background: url(\'http://evil.com/leak.png\')"/></svg>'
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("css-url.svg", malicious_svg.encode("utf-8"), "image/svg+xml")}
        data = {"folder": "projects"}
        res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert res.status_code == 400
        assert "Unsafe CSS" in res.json()["detail"]


@pytest.mark.anyio
async def test_reject_svg_with_processing_instruction(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    malicious_svg = '<?xml-stylesheet href="http://evil.com/style.css"?><svg xmlns="http://www.w3.org/2000/svg"><circle cx="10" cy="10" r="5"/></svg>'
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("pi-xss.svg", malicious_svg.encode("utf-8"), "image/svg+xml")}
        data = {"folder": "projects"}
        res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert res.status_code == 400
        assert "Forbidden XML processing instruction" in res.json()["detail"]


@pytest.mark.anyio
async def test_reject_disguised_executable(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    fake_png = b"MZ\x90\x00\x03\x00\x00\x00\x04\x00\x00\x00\xff\xff\x00\x00" + b"\x00" * 40
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("malware.png", fake_png, "image/png")}
        data = {"folder": "projects"}
        res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert res.status_code == 400
        assert "Unsupported or invalid image file content" in res.json()["detail"]


@pytest.mark.anyio
async def test_reject_invalid_folder(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("sample.png", png_bytes, "image/png")}
        data = {"folder": "../../unauthorized"}
        res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert res.status_code == 400
        assert "Invalid folder" in res.json()["detail"]


@pytest.mark.anyio
async def test_reject_oversized_file(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    # 5.1 MB dummy data
    oversized_bytes = b"\x89PNG\r\n\x1a\n" + b"X" * (5 * 1024 * 1024 + 100)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)
        files = {"file": ("huge.png", oversized_bytes, "image/png")}
        data = {"folder": "projects"}
        res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert res.status_code == 413
        assert "File exceeds maximum allowed size" in res.json()["detail"]


@pytest.mark.anyio
async def test_upload_media_and_project_persistence(auth_headers_and_cookies):
    headers, cookies = auth_headers_and_cookies
    webp_bytes = b"RIFF\x24\x00\x00\x00WEBPVP8 \x18\x00\x00\x00\x30\x01\x00\x9d\x01\x2a\x01\x00\x01\x00\x02\x00\x34\x25\xa4\x00\x03\x70\x00\xfe\xfb\xfd\xdf\x02\x00"
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        ac.cookies.update(cookies)

        # 1. Upload valid WebP image
        files = {"file": ("hero-graphic.webp", webp_bytes, "image/webp")}
        data = {"folder": "projects"}
        upload_res = await ac.post("/api/admin/cms/media/upload", files=files, data=data, headers=headers)
        assert upload_res.status_code == 201
        uploaded_url = upload_res.json()["url"]
        assert uploaded_url

        # 2. Create project using the uploaded URL
        test_proj_id = f"test-upload-{uuid.uuid4().hex[:6]}"
        proj_payload = {
            "id": test_proj_id,
            "title": "Uploaded Asset Project",
            "category": "AI / ML",
            "short_description": "Project with uploaded image asset.",
            "full_description": "Detailed project description for asset test.",
            "technologies": ["FastAPI", "React", "Cloudflare R2"],
            "image_url": uploaded_url,
            "alt_text": "Uploaded test preview",
            "is_featured": False,
            "is_published": True,
        }
        create_res = await ac.post("/api/admin/cms/projects", json=proj_payload, headers=headers)
        assert create_res.status_code == 201
        created_data = create_res.json()
        assert created_data["image_url"] == uploaded_url

        # 3. Verify public portfolio endpoint returns the new image URL
        public_res = await ac.get("/api/portfolio/content")
        assert public_res.status_code == 200
        matching = [p for p in public_res.json()["projects"] if p["id"] == test_proj_id]
        assert len(matching) == 1
        assert matching[0]["image"] == uploaded_url

        # 4. Clean up test project
        del_res = await ac.delete(f"/api/admin/cms/projects/{test_proj_id}", headers=headers)
        assert del_res.status_code == 200


@pytest.mark.anyio
async def test_upload_runtime_error_does_not_expose_internal_details(auth_headers_and_cookies, monkeypatch):
    from unittest.mock import AsyncMock, patch

    headers, cookies = auth_headers_and_cookies
    png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")

    transport = ASGITransport(app=app)
    with patch(
        "app.api.v1.endpoints.cms.storage_service.upload_asset",
        new=AsyncMock(side_effect=RuntimeError("FATAL: provider=r2 bucket=internal-prod-media")),
    ):
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            ac.cookies.update(cookies)
            res = await ac.post(
                "/api/admin/cms/media/upload",
                files={"file": ("sample.png", png_bytes, "image/png")},
                data={"folder": "projects"},
                headers=headers,
            )
            assert res.status_code == 500
            detail = res.json()["detail"]
            assert detail == "Media upload failed due to an internal storage error."
            assert "internal-prod-media" not in detail
            assert "r2" not in detail.lower()
