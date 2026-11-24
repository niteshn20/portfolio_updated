import json
import pytest
from app.db.session import SessionLocal
from app.services.snapshot import (
    validate_snapshot_payload,
    generate_and_commit_snapshot,
    SnapshotValidationError,
    FRONTEND_SNAPSHOT_PATH,
)
from app.services.deploy import enqueue_deployment_job, execute_deployment_job
from app.models.cms_meta import ContentVersion, DeploymentJob


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_snapshot_schema_validation_success():
    """Verifies that a complete payload passes schema validation."""
    valid_payload = {
        "siteSettings": {"heroHeadline": "Test Headline", "availabilityStatus": "Available"},
        "profile": {"name": "Nitesh"},
        "projects": [],
        "experiences": [],
        "educations": [],
        "skillCategories": [],
        "certifications": [],
        "socialLinks": [],
    }
    validate_snapshot_payload(valid_payload)


def test_snapshot_schema_validation_missing_entity():
    """Verifies that missing an entity raises SnapshotValidationError."""
    invalid_payload = {
        "siteSettings": {"heroHeadline": "Test Headline", "availabilityStatus": "Available"},
        "profile": {"name": "Nitesh"},
        # missing projects, experiences, etc.
    }
    with pytest.raises(SnapshotValidationError, match="Missing required snapshot entity"):
        validate_snapshot_payload(invalid_payload)


def test_snapshot_schema_validation_missing_essential_fields():
    """Verifies that empty headline or profile name raises SnapshotValidationError."""
    invalid_payload = {
        "siteSettings": {"heroHeadline": "", "availabilityStatus": "Available"},
        "profile": {"name": "Nitesh"},
        "projects": [],
        "experiences": [],
        "educations": [],
        "skillCategories": [],
        "certifications": [],
        "socialLinks": [],
    }
    with pytest.raises(SnapshotValidationError, match="heroHeadline"):
        validate_snapshot_payload(invalid_payload)


def test_atomic_snapshot_generation_and_idempotency(db_session):
    """
    Verifies:
    1. First call generates new version and atomically writes file.
    2. File on disk contains valid JSON and _meta.
    3. Second call with unchanged data detects duplicate hash and returns is_new_version=False.
    4. Force flag generates new version even when unchanged.
    """
    # 1. Generate snapshot
    v1, hash1, is_new1 = generate_and_commit_snapshot(db_session, "test_admin", force=True)
    db_session.commit()

    assert v1 > 0
    assert len(hash1) == 64
    assert is_new1 is True
    assert FRONTEND_SNAPSHOT_PATH.exists()

    # Verify file content
    with open(FRONTEND_SNAPSHOT_PATH, "r", encoding="utf-8") as f:
        file_data = json.load(f)
    assert file_data["_meta"]["version"] == v1
    assert file_data["_meta"]["hash"] == hash1

    # 2. Second call without force should detect duplicate content
    v2, hash2, is_new2 = generate_and_commit_snapshot(db_session, "test_admin", force=False)
    assert v2 == v1
    assert hash2 == hash1
    assert is_new2 is False

    # 3. Third call with force should increment version
    v3, hash3, is_new3 = generate_and_commit_snapshot(db_session, "test_admin", force=True)
    db_session.commit()
    assert v3 > v1
    assert is_new3 is True


def test_deployment_job_workflow(db_session):
    """
    Verifies that enqueue_deployment_job creates a PENDING job and
    execute_deployment_job completes with SUCCESS in local development.
    """
    v, _, _ = generate_and_commit_snapshot(db_session, "test_admin", force=True)
    db_session.commit()

    job = enqueue_deployment_job(db_session, v, trigger_source="test_runner")
    assert job.status == "PENDING"
    assert job.content_version == v

    executed_job = execute_deployment_job(db_session, job)
    assert executed_job.status == "SUCCESS"
    assert executed_job.error_message is None
    db_session.commit()
