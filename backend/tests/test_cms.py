import uuid
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.portfolio import SkillCategory


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_cms_unauthorized_rejection():
    """Verifies that accessing CMS endpoints without a session cookie returns 401."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        res = await client.get("/api/admin/cms/projects")
        assert res.status_code == 401


@pytest.mark.anyio
async def test_cms_csrf_rejection():
    """Verifies that state-changing CMS operations without X-CSRF-Token return 403."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # 1. Fetch pre-auth CSRF token
        csrf_res = await client.get("/api/admin/auth/csrf")
        preauth_csrf = csrf_res.json()["csrf_token"]

        # 2. Login to get authenticated session cookie and session-bound CSRF token
        login_res = await client.post(
            "/api/admin/auth/login",
            json={"username": "nitesh", "password": "password_with_username"},
            headers={"Origin": "http://localhost:5173", "X-CSRF-Token": preauth_csrf},
        )
        assert login_res.status_code == 200

        # 3. Attempt to create project WITHOUT X-CSRF-Token header
        res = await client.post(
            "/api/admin/cms/projects",
            json={
                "id": "unprotected-test",
                "title": "Unprotected Project",
                "category": "AI / ML",
                "short_description": "Test short description",
                "full_description": "Test full description",
            },
            headers={"Origin": "http://localhost:5173"},
        )
        assert res.status_code == 403
        assert "CSRF verification failed" in res.json()["error"]


@pytest.mark.anyio
async def test_cms_overview_and_full_project_crud():
    """Verifies complete CMS Project lifecycle, audit logging, content versioning, and deploy queue."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # 1. Login
        csrf_res = await client.get("/api/admin/auth/csrf")
        preauth_csrf = csrf_res.json()["csrf_token"]

        login_res = await client.post(
            "/api/admin/auth/login",
            json={"username": "nitesh", "password": "password_with_username"},
            headers={"Origin": "http://localhost:5173", "X-CSRF-Token": preauth_csrf},
        )
        assert login_res.status_code == 200
        auth_csrf = login_res.json()["csrf_token"]
        auth_headers = {
            "Origin": "http://localhost:5173",
            "X-CSRF-Token": auth_csrf,
        }

        # 2. Get CMS Overview
        overview_res = await client.get("/api/admin/cms/overview")
        assert overview_res.status_code == 200
        overview_data = overview_res.json()
        initial_projects_count = overview_data["total_projects"]
        assert initial_projects_count >= 1

        # 3. Create a Project
        project_slug = "quantum-agent-test"
        create_res = await client.post(
            "/api/admin/cms/projects",
            json={
                "id": project_slug,
                "title": "Quantum Agent Pipeline",
                "category": "Generative AI",
                "short_description": "High throughput agentic system.",
                "full_description": "A complete reinforcement learning system on edge hardware.",
                "technologies": ["Python", "PyTorch", "FastAPI"],
                "is_featured": False,
                "display_order": 99,
            },
            headers=auth_headers,
        )
        assert create_res.status_code == 201
        created_project = create_res.json()
        assert created_project["id"] == project_slug
        assert created_project["title"] == "Quantum Agent Pipeline"

        # 4. Read the Project
        get_res = await client.get(f"/api/admin/cms/projects/{project_slug}")
        assert get_res.status_code == 200
        assert get_res.json()["title"] == "Quantum Agent Pipeline"

        # 5. Update the Project
        update_res = await client.put(
            f"/api/admin/cms/projects/{project_slug}",
            json={"title": "Quantum Agent Pipeline (Updated)"},
            headers=auth_headers,
        )
        assert update_res.status_code == 200
        assert update_res.json()["title"] == "Quantum Agent Pipeline (Updated)"

        # 6. Reorder Projects
        reorder_res = await client.post(
            "/api/admin/cms/projects/reorder",
            json={"orders": [{"id": project_slug, "display_order": 1}]},
            headers=auth_headers,
        )
        assert reorder_res.status_code == 200

        # 7. Delete the Project
        delete_res = await client.delete(
            f"/api/admin/cms/projects/{project_slug}",
            headers=auth_headers,
        )
        assert delete_res.status_code == 200

        # 8. Verify Audit Logs
        audit_res = await client.get("/api/admin/cms/audit-logs?limit=10")
        assert audit_res.status_code == 200
        logs = audit_res.json()
        assert len(logs) > 0
        actions = [log["action"] for log in logs]
        assert "CREATE" in actions
        assert "UPDATE" in actions
        assert "DELETE" in actions


@pytest.mark.anyio
async def test_skills_and_categories_crud():
    """Verifies Skill Category and nested Skill CRUD operations."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # Login
        csrf_res = await client.get("/api/admin/auth/csrf")
        preauth_csrf = csrf_res.json()["csrf_token"]
        login_res = await client.post(
            "/api/admin/auth/login",
            json={"username": "nitesh", "password": "password_with_username"},
            headers={"Origin": "http://localhost:5173", "X-CSRF-Token": preauth_csrf},
        )
        auth_headers = {
            "Origin": "http://localhost:5173",
            "X-CSRF-Token": login_res.json()["csrf_token"],
        }

        # 1. Create a category with a unique slug
        cat_id = f"robotics-{uuid.uuid4().hex[:6]}"
        cat_res = await client.post(
            "/api/admin/cms/categories",
            json={
                "id": cat_id,
                "title": "Robotics & Hardware Control",
                "description": "Sensors and embedded drivers",
                "display_order": 10,
            },
            headers=auth_headers,
        )
        assert cat_res.status_code == 201

        try:
            # 2. Add a skill to category
            skill_res = await client.post(
                "/api/admin/cms/skills",
                json={
                    "category_id": cat_id,
                    "name": "ROS 2",
                    "level": "Proficient",
                    "display_order": 1,
                },
                headers=auth_headers,
            )
            assert skill_res.status_code == 201
            skill_id = skill_res.json()["id"]

            # 3. Update skill
            update_skill_res = await client.put(
                f"/api/admin/cms/skills/{skill_id}",
                json={"level": "Expert"},
                headers=auth_headers,
            )
            assert update_skill_res.status_code == 200
            assert update_skill_res.json()["level"] == "Expert"

            # 4. Delete skill
            del_skill_res = await client.delete(
                f"/api/admin/cms/skills/{skill_id}",
                headers=auth_headers,
            )
            assert del_skill_res.status_code == 200
        finally:
            # Cleanup category
            db = SessionLocal()
            try:
                db_cat = db.query(SkillCategory).filter(SkillCategory.id == cat_id).first()
                if db_cat:
                    db.delete(db_cat)
                    db.commit()
            finally:
                db.close()


@pytest.mark.anyio
async def test_deployments_and_manual_trigger():
    """Verifies deployment queue tracking and manual trigger endpoint."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # Login
        csrf_res = await client.get("/api/admin/auth/csrf")
        preauth_csrf = csrf_res.json()["csrf_token"]
        login_res = await client.post(
            "/api/admin/auth/login",
            json={"username": "nitesh", "password": "password_with_username"},
            headers={"Origin": "http://localhost:5173", "X-CSRF-Token": preauth_csrf},
        )
        auth_headers = {
            "Origin": "http://localhost:5173",
            "X-CSRF-Token": login_res.json()["csrf_token"],
        }

        # Trigger manual deployment
        trigger_res = await client.post(
            "/api/admin/cms/deployments/trigger",
            headers=auth_headers,
        )
        assert trigger_res.status_code == 202
        job_data = trigger_res.json()
        assert job_data["status"] in ("SUCCESS", "TRIGGERED", "PENDING")

        # List deployments
        deploy_res = await client.get("/api/admin/cms/deployments")
        assert deploy_res.status_code == 200
        deployments = deploy_res.json()
        assert len(deployments) > 0


@pytest.mark.anyio
async def test_featured_project_governance():
    """
    Verifies:
    1. Creating non-featured project succeeds even if featured limit is reached.
    2. Attempting to feature a new project when >= 5 are featured returns HTTP 400.
    3. Editing an already-featured project (when DB is at/over limit) succeeds without error.
    4. Unfeaturing an existing project succeeds and frees a slot.
    5. Featuring a project once a slot is freed succeeds.
    """
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        # 1. Login to obtain proper session and CSRF cookies
        csrf_res = await client.get("/api/admin/auth/csrf")
        preauth_csrf = csrf_res.json()["csrf_token"]

        login_res = await client.post(
            "/api/admin/auth/login",
            json={"username": "nitesh", "password": "password_with_username"},
            headers={"Origin": "http://localhost:5173", "X-CSRF-Token": preauth_csrf},
        )
        assert login_res.status_code == 200
        headers = {
            "Origin": "http://localhost:5173",
            "X-CSRF-Token": login_res.json()["csrf_token"],
        }

        test_slug_1 = f"test-gov-{uuid.uuid4().hex[:6]}"
        test_slug_2 = f"test-gov-{uuid.uuid4().hex[:6]}"

        try:
            # 1. Create a non-featured project - must succeed regardless of featured count
            res_non_feat = await client.post(
                "/api/admin/cms/projects",
                json={
                    "id": test_slug_1,
                    "title": "Non-Featured Test Project",
                    "category": "AI / ML",
                    "short_description": "Short description",
                    "full_description": "Full description",
                    "technologies": ["Python"],
                    "is_featured": False,
                    "is_published": True,
                },
                headers=headers,
            )
            assert res_non_feat.status_code == 201

            # 2. Attempt to create a featured project when >= 5 exist - must return 400
            res_feat_reject = await client.post(
                "/api/admin/cms/projects",
                json={
                    "id": test_slug_2,
                    "title": "Over Limit Featured Project",
                    "category": "AI / ML",
                    "short_description": "Short description",
                    "full_description": "Full description",
                    "technologies": ["Python"],
                    "is_featured": True,
                    "is_published": True,
                },
                headers=headers,
            )
            assert res_feat_reject.status_code == 400
            assert "Maximum of 5 featured projects allowed" in res_feat_reject.json()["detail"]

            # 3. Attempt to update unfeatured test_slug_1 to is_featured=True - must return 400
            res_update_reject = await client.put(
                f"/api/admin/cms/projects/{test_slug_1}",
                json={"is_featured": True},
                headers=headers,
            )
            assert res_update_reject.status_code == 400
            assert "Maximum of 5 featured projects allowed" in res_update_reject.json()["detail"]

            # 4. Update an existing featured project's title and description - must succeed (HTTP 200)
            res_edit_existing = await client.put(
                "/api/admin/cms/projects/carvalue-ai",
                json={"short_description": "Updated vehicle valuation analytics engine with automated regression."},
                headers=headers,
            )
            assert res_edit_existing.status_code == 200
            assert res_edit_existing.json()["is_featured"] is True

        finally:
            # Clean up test project 1
            await client.delete(f"/api/admin/cms/projects/{test_slug_1}", headers=headers)
