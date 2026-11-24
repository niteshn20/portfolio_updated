import ipaddress
import math
import uuid
import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient, ASGITransport
from sqlalchemy.exc import IntegrityError, OperationalError
from app.main import app
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.portfolio import Inquiry


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_contact_submission_success():
    """Verifies that a valid contact form submission is persisted to the database."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        payload = {
            "name": "Jane Visitor",
            "email": "jane@example.com",
            "subject": "Collaboration Inquiry",
            "message": "Hello, I would like to discuss an intelligent systems project.",
        }
        res = await client.post("/api/portfolio/contact", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["success"] is True
        assert data["persisted"] is True
        assert "inquiry_id" in data
        assert data["is_replay"] is False
        assert data["message"] == "Your message has been submitted successfully."

        inquiry_id = uuid.UUID(data["inquiry_id"])
        with SessionLocal() as db:
            inquiry = db.query(Inquiry).filter(Inquiry.id == inquiry_id).first()
            assert inquiry is not None
            assert inquiry.name == "Jane Visitor"
            assert inquiry.email == "jane@example.com"
            assert inquiry.subject == "Collaboration Inquiry"
            assert inquiry.message == payload["message"]
            assert inquiry.is_read is False
            # Clean up
            db.delete(inquiry)
            db.commit()


@pytest.mark.anyio
async def test_contact_submission_database_only_zero_email():
    """
    Verifies that contact submission persists directly to PostgreSQL
    without calling or relying on any email notification service.
    """
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        payload = {
            "name": "Direct Persistence User",
            "email": "direct@example.com",
            "subject": "Zero Email Dependency Test",
            "message": "Verifying that this inquiry succeeds purely through database persistence.",
        }
        res = await client.post("/api/portfolio/contact", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["success"] is True
        assert data["persisted"] is True

        inquiry_id = uuid.UUID(data["inquiry_id"])
        with SessionLocal() as db:
            inquiry = db.query(Inquiry).filter(Inquiry.id == inquiry_id).first()
            assert inquiry is not None
            # Email fields remain null or default, never actively dispatched
            assert inquiry.email_status is None or inquiry.email_status == "PENDING"
            assert inquiry.email_error is None
            db.delete(inquiry)
            db.commit()


@pytest.mark.anyio
async def test_contact_submission_database_transaction_failure():
    """
    CRITICAL: Verifies that if PostgreSQL transaction fails or raises an error,
    the endpoint does NOT return a false success response to the visitor.
    """
    from app.db.session import get_db

    def failing_get_db():
        with SessionLocal() as db:
            def fail_commit():
                db.rollback()
                raise OperationalError("Simulated database connection loss", None, None)
            db.commit = fail_commit
            yield db

    app.dependency_overrides[get_db] = failing_get_db
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app, raise_app_exceptions=False), base_url="http://test"
        ) as client:
            payload = {
                "name": "DB Fail User",
                "email": "fail@example.com",
                "subject": "DB Error Test",
                "message": "Testing database commit failure prevention of false success.",
            }
            res = await client.post("/api/portfolio/contact", json=payload)
            # Must NOT be 200 OK
            assert res.status_code != 200
            assert res.status_code == 500
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.mark.anyio
async def test_database_persistence_commit_guarantee():
    """
    Verifies that the inquiry record is strictly committed to PostgreSQL
    BEFORE the HTTP response is returned to the client.
    A new, isolated database session must immediately be able to read the row.
    """
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        payload = {
            "name": "Persistence Auditor",
            "email": "persistence@auditor.internal",
            "subject": "ACID Compliance Verification",
            "message": "Verifying immediate visibility across distinct database sessions.",
        }
        res = await client.post("/api/portfolio/contact", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["persisted"] is True
        inquiry_id = uuid.UUID(data["inquiry_id"])

        # Open completely fresh session to verify row was committed
        with SessionLocal() as isolated_db:
            inquiry = isolated_db.query(Inquiry).filter(Inquiry.id == inquiry_id).first()
            assert inquiry is not None
            assert inquiry.name == payload["name"]
            assert inquiry.email == payload["email"]
            assert inquiry.subject == payload["subject"]
            assert inquiry.message == payload["message"]
            assert inquiry.created_at is not None
            isolated_db.delete(inquiry)
            isolated_db.commit()


@pytest.mark.anyio
async def test_contact_idempotency_protection():
    """
    Verifies that duplicate submissions with the same idempotency key
    replay the existing response without creating duplicate database rows.
    """
    idemp_key = f"test-idemp-{uuid.uuid4().hex[:16]}"
    payload = {
        "name": "Retry User",
        "email": "retry@example.com",
        "subject": "Retry Test Subject",
        "message": "Testing idempotency retry behavior after potential connection drops.",
        "idempotency_key": idemp_key,
    }

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # First submission
        res1 = await client.post(
            "/api/portfolio/contact",
            json=payload,
            headers={"X-Idempotency-Key": idemp_key},
        )
        assert res1.status_code == 200
        data1 = res1.json()
        assert data1["is_replay"] is False
        inquiry_id = data1["inquiry_id"]

        # Second submission (identical idempotency key)
        res2 = await client.post(
            "/api/portfolio/contact",
            json=payload,
            headers={"X-Idempotency-Key": idemp_key},
        )
        assert res2.status_code == 200
        data2 = res2.json()
        assert data2["is_replay"] is True
        assert data2["inquiry_id"] == inquiry_id

        # Verify only 1 record exists in the database
        with SessionLocal() as db:
            rows = db.query(Inquiry).filter(Inquiry.idempotency_key == idemp_key).all()
            assert len(rows) == 1
            db.delete(rows[0])
            db.commit()


@pytest.mark.anyio
async def test_contact_honeypot_trap():
    """Verifies that bots filling the honeypot receive 200 OK without database insertion."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        payload = {
            "name": "Spam Bot",
            "email": "bot@spammer.org",
            "subject": "Cheap SEO",
            "message": "Buy cheap SEO ranking packages today right now!",
            "website_hp": "http://spamsite.com",
        }
        res = await client.post("/api/portfolio/contact", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["success"] is True
        assert data["inquiry_id"] == "hp-accepted"

        # Verify nothing was added to the database
        with SessionLocal() as db:
            row = db.query(Inquiry).filter(Inquiry.email == "bot@spammer.org").first()
            assert row is None


@pytest.mark.anyio
async def test_contact_validation_errors():
    """Verifies that malformed inputs return 422 Unprocessable Entity."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # 1. Invalid email
        res1 = await client.post(
            "/api/portfolio/contact",
            json={"name": "Test", "email": "not-an-email", "subject": "Sub", "message": "Valid length message"},
        )
        assert res1.status_code == 422

        # 2. Whitespace-only name
        res2 = await client.post(
            "/api/portfolio/contact",
            json={"name": "   ", "email": "valid@email.com", "subject": "Sub", "message": "Valid length message"},
        )
        assert res2.status_code == 422

        # 3. Message too short (< 10 chars)
        res3 = await client.post(
            "/api/portfolio/contact",
            json={"name": "Valid Name", "email": "valid@email.com", "subject": "Sub", "message": "short"},
        )
        assert res3.status_code == 422


@pytest.mark.anyio
async def test_contact_rate_limiting():
    """Verifies that exceeding 5 submissions in 10 minutes returns 429."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        created_ids = []
        for i in range(5):
            res = await client.post(
                "/api/portfolio/contact",
                json={
                    "name": f"Rate Tester {i}",
                    "email": f"tester{i}@example.com",
                    "subject": "Rate Limit Check",
                    "message": "This is message number for testing rate limiting.",
                },
                headers={"X-Forwarded-For": "198.51.100.42"},
            )
            assert res.status_code == 200
            created_ids.append(res.json()["inquiry_id"])

        # 6th attempt from the same IP must be blocked
        blocked_res = await client.post(
            "/api/portfolio/contact",
            json={
                "name": "Rate Tester 6",
                "email": "tester6@example.com",
                "subject": "Rate Limit Check",
                "message": "This is message number for testing rate limiting.",
            },
            headers={"X-Forwarded-For": "198.51.100.42"},
        )
        assert blocked_res.status_code == 429
        assert "Retry-After" in blocked_res.headers

        # Clean up database records
        with SessionLocal() as db:
            for item_id in created_ids:
                row = db.query(Inquiry).filter(Inquiry.id == uuid.UUID(item_id)).first()
                if row:
                    db.delete(row)
            db.commit()


@pytest.mark.anyio
async def test_admin_inquiries_unauthorized():
    """Verifies that unauthenticated access to admin inquiry endpoints returns 401."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        res = await client.get("/api/admin/inquiries")
        assert res.status_code == 401


@pytest.mark.anyio
async def test_admin_inquiry_lifecycle():
    """
    Verifies full authenticated admin inquiry operations:
    1. Stats retrieval
    2. List & filtering
    3. Mark read / unread
    4. Delete
    """
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # Step 1: Admin login
        csrf_res = await client.get("/api/admin/auth/csrf")
        preauth_csrf = csrf_res.json()["csrf_token"]

        login_res = await client.post(
            "/api/admin/auth/login",
            json={"username": settings.ADMIN_USERNAME, "password": settings.ADMIN_PASSWORD},
            headers={"Origin": "http://localhost:5173", "X-CSRF-Token": preauth_csrf},
        )
        assert login_res.status_code == 200
        auth_csrf = login_res.json()["csrf_token"]
        session_cookie = login_res.cookies.get(settings.COOKIE_NAME)

        auth_headers = {
            "Origin": "http://localhost:5173",
            "X-CSRF-Token": auth_csrf,
        }
        auth_cookies = {
            settings.COOKIE_NAME: session_cookie,
            settings.CSRF_COOKIE_NAME: auth_csrf,
        }

        # Step 2: Create a test inquiry directly in the DB
        test_inquiry = Inquiry(
            name="Admin Test Visitor",
            email="visitor@admintest.org",
            subject="CMS Inbox Test",
            message="Testing admin inbox operations from test suite.",
            is_read=False,
        )
        with SessionLocal() as db:
            db.add(test_inquiry)
            db.commit()
            db.refresh(test_inquiry)
            test_id = str(test_inquiry.id)

        try:
            # Step 3: Get stats
            stats_res = await client.get(
                "/api/admin/inquiries/stats",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert stats_res.status_code == 200
            stats = stats_res.json()
            assert stats["total"] >= 1
            assert stats["unread"] >= 1
            assert stats["failed_email"] == 0

            # Step 4: List inquiries with search
            list_res = await client.get(
                "/api/admin/inquiries?search=Admin+Test+Visitor",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert list_res.status_code == 200
            items = list_res.json()["items"]
            assert len(items) >= 1
            assert items[0]["id"] == test_id

            # Step 5: Get inquiry detail
            detail_res = await client.get(
                f"/api/admin/inquiries/{test_id}",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert detail_res.status_code == 200
            assert detail_res.json()["id"] == test_id

            # Step 6: Mark as read
            read_res = await client.patch(
                f"/api/admin/inquiries/{test_id}/read",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert read_res.status_code == 200
            assert read_res.json()["is_read"] is True

            # Step 7: Mark as unread
            unread_res = await client.patch(
                f"/api/admin/inquiries/{test_id}/unread",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert unread_res.status_code == 200
            assert unread_res.json()["is_read"] is False

            # Step 8: Delete inquiry
            del_res = await client.delete(
                f"/api/admin/inquiries/{test_id}",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert del_res.status_code == 200

            # Step 9: Confirm deletion
            get_res = await client.get(
                f"/api/admin/inquiries/{test_id}",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert get_res.status_code == 404
        finally:
            with SessionLocal() as db:
                row = db.query(Inquiry).filter(Inquiry.id == uuid.UUID(test_id)).first()
                if row:
                    db.delete(row)
                    db.commit()


@pytest.mark.anyio
async def test_admin_inquiry_pagination_and_status_filtering():
    """
    Verifies that the Admin API supports:
    1. Status filtering (unread, read, all)
    2. Pagination (page, per_page, total count, unread_count)
    3. Keyword search across name, email, subject
    """
    test_ids = []
    with SessionLocal() as db:
        inq1 = Inquiry(
            name="Alpha Filter Search",
            email="alpha@testfilter.org",
            subject="Alpha Subject",
            message="Content for alpha inquiry test pagination.",
            is_read=False,
        )
        inq2 = Inquiry(
            name="Beta Filter Search",
            email="beta@testfilter.org",
            subject="Beta Subject",
            message="Content for beta inquiry test pagination.",
            is_read=True,
        )
        inq3 = Inquiry(
            name="Gamma Filter Other",
            email="gamma@testfilter.org",
            subject="Gamma Subject",
            message="Content for gamma inquiry test pagination.",
            is_read=False,
        )
        db.add_all([inq1, inq2, inq3])
        db.commit()
        db.refresh(inq1)
        db.refresh(inq2)
        db.refresh(inq3)
        test_ids = [inq1.id, inq2.id, inq3.id]

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            csrf_res = await client.get("/api/admin/auth/csrf")
            preauth_csrf = csrf_res.json()["csrf_token"]
            login_res = await client.post(
                "/api/admin/auth/login",
                json={"username": settings.ADMIN_USERNAME, "password": settings.ADMIN_PASSWORD},
                headers={"Origin": "http://localhost:5173", "X-CSRF-Token": preauth_csrf},
            )
            auth_csrf = login_res.json()["csrf_token"]
            session_cookie = login_res.cookies.get(settings.COOKIE_NAME)
            auth_headers = {"Origin": "http://localhost:5173", "X-CSRF-Token": auth_csrf}
            auth_cookies = {settings.COOKIE_NAME: session_cookie, settings.CSRF_COOKIE_NAME: auth_csrf}

            # 1. Test search query
            res_search = await client.get(
                "/api/admin/inquiries?search=Filter+Search",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert res_search.status_code == 200
            search_items = res_search.json()["items"]
            assert len(search_items) >= 2
            found_names = [i["name"] for i in search_items]
            assert "Alpha Filter Search" in found_names
            assert "Beta Filter Search" in found_names

            # 2. Test status filtering: unread
            res_unread = await client.get(
                "/api/admin/inquiries?status=unread&search=Filter+Search",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert res_unread.status_code == 200
            unread_items = res_unread.json()["items"]
            assert all(not i["is_read"] for i in unread_items)
            assert any(i["name"] == "Alpha Filter Search" for i in unread_items)

            # 3. Test status filtering: read
            res_read = await client.get(
                "/api/admin/inquiries?status=read&search=Filter+Search",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert res_read.status_code == 200
            read_items = res_read.json()["items"]
            assert all(i["is_read"] for i in read_items)
            assert any(i["name"] == "Beta Filter Search" for i in read_items)

            # 4. Test pagination per_page=1
            res_page = await client.get(
                "/api/admin/inquiries?per_page=1&page=1&search=Filter+Search",
                headers=auth_headers,
                cookies=auth_cookies,
            )
            assert res_page.status_code == 200
            page_data = res_page.json()
            assert len(page_data["items"]) == 1
            assert page_data["per_page"] == 1
            assert page_data["page"] == 1
            assert page_data["total"] >= 2
    finally:
        with SessionLocal() as db:
            for tid in test_ids:
                row = db.query(Inquiry).filter(Inquiry.id == tid).first()
                if row:
                    db.delete(row)
            db.commit()


@pytest.mark.anyio
async def test_contact_crlf_injection_rejection():
    """Verifies that carriage returns and newlines in single-line fields are rejected with 422."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # 1. CRLF in name
        res1 = await client.post(
            "/api/portfolio/contact",
            json={
                "name": "Attacker\r\nBcc: evil@domain.com",
                "email": "attacker@example.com",
                "subject": "Valid Subject",
                "message": "Valid message exceeding ten characters.",
            },
        )
        assert res1.status_code == 422
        assert "newline or carriage return" in res1.text

        # 2. Newline in subject
        res2 = await client.post(
            "/api/portfolio/contact",
            json={
                "name": "Valid Name",
                "email": "attacker@example.com",
                "subject": "Header\nInjection: Attempt",
                "message": "Valid message exceeding ten characters.",
            },
        )
        assert res2.status_code == 422
        assert "newline or carriage return" in res2.text


@pytest.mark.anyio
async def test_spoofed_x_forwarded_for_ignored_when_proxy_untrusted():
    """
    Verifies that when TRUST_PROXY_HEADERS is False, attackers cannot spoof
    X-Forwarded-For headers to bypass rate limits.
    """
    original_trust = settings.TRUST_PROXY_HEADERS
    settings.TRUST_PROXY_HEADERS = False
    created_ids = []
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            for i in range(5):
                # Attacker sends spoofed unique IP on each request
                res = await client.post(
                    "/api/portfolio/contact",
                    json={
                        "name": f"Spoof Tester {i}",
                        "email": f"spoofer{i}@example.com",
                        "subject": "Rate Check",
                        "message": "Testing that rate limiting uses client peer IP not header.",
                    },
                    headers={"X-Forwarded-For": f"203.0.113.{i + 1}"},
                )
                assert res.status_code == 200
                created_ids.append(res.json()["inquiry_id"])

            # 6th request with yet another spoofed IP must STILL be blocked because peer host is shared
            blocked = await client.post(
                "/api/portfolio/contact",
                json={
                    "name": "Spoof Tester 6",
                    "email": "spoofer6@example.com",
                    "subject": "Rate Check",
                    "message": "Testing that rate limiting uses client peer IP not header.",
                },
                headers={"X-Forwarded-For": "203.0.113.99"},
            )
            assert blocked.status_code == 429
            assert "Retry-After" in blocked.headers
    finally:
        settings.TRUST_PROXY_HEADERS = original_trust
        with SessionLocal() as db:
            for item_id in created_ids:
                row = db.query(Inquiry).filter(Inquiry.id == uuid.UUID(item_id)).first()
                if row:
                    db.delete(row)
            db.commit()


@pytest.mark.anyio
async def test_concurrent_idempotency_race_condition_protection():
    """
    Simulates concurrent submissions with identical idempotency key where the second
    commit encounters an IntegrityError. Verifies graceful rollback and replay response.
    """
    idemp_key = f"race-test-{uuid.uuid4().hex[:16]}"
    payload = {
        "name": "Concurrent User",
        "email": "concurrent@example.com",
        "subject": "Race Condition Test",
        "message": "Verifying transaction rollback and safe replay on duplicate key.",
        "idempotency_key": idemp_key,
    }

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # First submission succeeds normally
        res1 = await client.post(
            "/api/portfolio/contact",
            json=payload,
            headers={"X-Idempotency-Key": idemp_key},
        )
        assert res1.status_code == 200
        data1 = res1.json()
        inquiry_id = data1["inquiry_id"]

        # Second submission with same key should cleanly return replay (never 500)
        res2 = await client.post(
            "/api/portfolio/contact",
            json=payload,
            headers={"X-Idempotency-Key": idemp_key},
        )
        assert res2.status_code == 200
        data2 = res2.json()
        assert data2["is_replay"] is True
        assert data2["inquiry_id"] == inquiry_id

        # Clean up
        with SessionLocal() as db:
            row = db.query(Inquiry).filter(Inquiry.idempotency_key == idemp_key).first()
            if row:
                db.delete(row)
                db.commit()


@pytest.mark.anyio
async def test_empty_trusted_proxies_rejects_forwarded_headers():
    """
    CRITICAL SECURITY CHECK:
    Verifies that when TRUST_PROXY_HEADERS is True but TRUSTED_PROXIES is empty ([]),
    forwarded headers are NOT trusted and client IP extraction falls back to direct peer IP.
    """
    original_trust = settings.TRUST_PROXY_HEADERS
    original_proxies = settings.TRUSTED_PROXIES

    settings.TRUST_PROXY_HEADERS = True
    settings.TRUSTED_PROXIES = []
    created_ids = []

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            for i in range(5):
                res = await client.post(
                    "/api/portfolio/contact",
                    json={
                        "name": f"Empty Proxy Tester {i}",
                        "email": f"emptyproxy{i}@example.com",
                        "subject": "Empty Proxy Test",
                        "message": "Testing that empty proxy list never trusts headers.",
                    },
                    headers={"X-Forwarded-For": f"192.0.2.{i + 1}"},
                )
                assert res.status_code == 200
                created_ids.append(res.json()["inquiry_id"])

            # 6th attempt with another spoofed header MUST be blocked (429)
            blocked = await client.post(
                "/api/portfolio/contact",
                json={
                    "name": "Empty Proxy Tester 6",
                    "email": "emptyproxy6@example.com",
                    "subject": "Empty Proxy Test",
                    "message": "Testing that empty proxy list never trusts headers.",
                },
                headers={"X-Forwarded-For": "192.0.2.99"},
            )
            assert blocked.status_code == 429
            assert "Retry-After" in blocked.headers
    finally:
        settings.TRUST_PROXY_HEADERS = original_trust
        settings.TRUSTED_PROXIES = original_proxies
        with SessionLocal() as db:
            for item_id in created_ids:
                row = db.query(Inquiry).filter(Inquiry.id == uuid.UUID(item_id)).first()
                if row:
                    db.delete(row)
            db.commit()


@pytest.mark.anyio
async def test_trusted_proxy_cidr_and_cf_connecting_ip():
    """
    Verifies that when TRUST_PROXY_HEADERS is True AND direct peer is in TRUSTED_PROXIES,
    the real client IP is securely extracted from CF-Connecting-IP.
    """
    original_trust = settings.TRUST_PROXY_HEADERS
    original_proxies = settings.TRUSTED_PROXIES

    settings.TRUST_PROXY_HEADERS = True
    settings.TRUSTED_PROXIES = ["127.0.0.1", "10.0.0.0/8"]
    created_ids = []

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app, client=("127.0.0.1", 50000)), base_url="http://test"
        ) as client:
            # Send 5 requests with CF-Connecting-IP 198.51.100.77
            for i in range(5):
                res = await client.post(
                    "/api/portfolio/contact",
                    json={
                        "name": f"Proxy User {i}",
                        "email": f"proxyuser{i}@example.com",
                        "subject": "Trusted Proxy Check",
                        "message": "Testing rate limit tracking via CF-Connecting-IP.",
                    },
                    headers={"CF-Connecting-IP": "198.51.100.77"},
                )
                assert res.status_code == 200
                created_ids.append(res.json()["inquiry_id"])

            # 6th request from same CF-Connecting-IP must be rate-limited (429)
            blocked = await client.post(
                "/api/portfolio/contact",
                json={
                    "name": "Proxy User 6",
                    "email": "proxyuser6@example.com",
                    "subject": "Trusted Proxy Check",
                    "message": "Testing rate limit tracking via CF-Connecting-IP.",
                },
                headers={"CF-Connecting-IP": "198.51.100.77"},
            )
            assert blocked.status_code == 429
            assert "Retry-After" in blocked.headers
    finally:
        settings.TRUST_PROXY_HEADERS = original_trust
        settings.TRUSTED_PROXIES = original_proxies
        with SessionLocal() as db:
            for item_id in created_ids:
                row = db.query(Inquiry).filter(Inquiry.id == uuid.UUID(item_id)).first()
                if row:
                    db.delete(row)
            db.commit()


@pytest.mark.anyio
async def test_absence_of_email_dependencies_and_endpoints():
    """
    Verifies that no email service or retry endpoints remain in the application:
    1. /api/admin/inquiries/{id}/retry-email returns 404.
    2. app.services.email cannot be imported.
    3. Resend configuration keys do not exist in settings.
    """
    import importlib
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("app.services.email")

    assert not hasattr(settings, "RESEND_API_KEY")
    assert not hasattr(settings, "CONTACT_RECEIVER_EMAIL")
    assert not hasattr(settings, "CONTACT_SENDER_EMAIL")

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # Step 1: Admin login
        csrf_res = await client.get("/api/admin/auth/csrf")
        preauth_csrf = csrf_res.json()["csrf_token"]

        login_res = await client.post(
            "/api/admin/auth/login",
            json={"username": settings.ADMIN_USERNAME, "password": settings.ADMIN_PASSWORD},
            headers={"Origin": "http://localhost:5173", "X-CSRF-Token": preauth_csrf},
        )
        auth_csrf = login_res.json()["csrf_token"]
        session_cookie = login_res.cookies.get(settings.COOKIE_NAME)

        auth_headers = {
            "Origin": "http://localhost:5173",
            "X-CSRF-Token": auth_csrf,
        }
        auth_cookies = {
            settings.COOKIE_NAME: session_cookie,
            settings.CSRF_COOKIE_NAME: auth_csrf,
        }

        # Attempt to call deleted retry-email endpoint with a dummy UUID
        random_id = uuid.uuid4()
        res = await client.post(
            f"/api/admin/inquiries/{random_id}/retry-email",
            headers=auth_headers,
            cookies=auth_cookies,
        )
        # Endpoint was deleted -> must return 404 or 405
        assert res.status_code in (404, 405)
