import hashlib
import json
import logging
import os
import tempfile
from pathlib import Path
from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.api.v1.endpoints.portfolio import get_published_content
from app.models.cms_meta import ContentVersion, DeploymentJob

logger = logging.getLogger(__name__)

FRONTEND_SNAPSHOT_PATH = (
    Path(__file__).resolve().parent.parent.parent.parent
    / "frontend"
    / "src"
    / "data"
    / "portfolio-content.json"
)

REQUIRED_ENTITIES = (
    "siteSettings",
    "profile",
    "projects",
    "experiences",
    "educations",
    "skillCategories",
    "certifications",
    "socialLinks",
)


class SnapshotValidationError(Exception):
    """Raised when generated snapshot fails structural or integrity validation."""
    pass


def validate_snapshot_payload(data: Dict[str, Any]) -> None:
    """Validates structural completeness and essential fields of the snapshot before writing."""
    if not isinstance(data, dict):
        raise SnapshotValidationError("Snapshot payload must be a JSON dictionary.")

    for entity in REQUIRED_ENTITIES:
        if entity not in data or data[entity] is None:
            raise SnapshotValidationError(f"Missing required snapshot entity: '{entity}'.")

    # Validate essential fields
    settings = data.get("siteSettings")
    if not isinstance(settings, dict):
        raise SnapshotValidationError("'siteSettings' must be a dictionary.")
    if not settings.get("heroHeadline"):
        raise SnapshotValidationError("'siteSettings.heroHeadline' must be a non-empty string.")
    if not settings.get("availabilityStatus"):
        raise SnapshotValidationError("'siteSettings.availabilityStatus' must be specified.")

    profile = data.get("profile")
    if not isinstance(profile, dict):
        raise SnapshotValidationError("'profile' must be a dictionary.")
    if not profile.get("name"):
        raise SnapshotValidationError("'profile.name' must be a non-empty string.")

    # Validate list entities
    for list_key in ("projects", "experiences", "educations", "skillCategories", "certifications", "socialLinks"):
        if not isinstance(data.get(list_key), list):
            raise SnapshotValidationError(f"'{list_key}' must be a list.")


def generate_and_commit_snapshot(
    db: Session, admin_username: str, force: bool = False
) -> Tuple[int, str, bool]:
    """
    1. Extracts full published portfolio content from PostgreSQL.
    2. Validates schema and entity completeness.
    3. Calculates deterministic SHA-256 digest of payload.
    4. Checks idempotency: if content is unchanged and not forced, returns existing version.
    5. Increments and persists ContentVersion in PostgreSQL.
    6. Safely and atomically writes local snapshot using NamedTemporaryFile and os.replace.
    7. Returns (version, hash, is_new_version).
    """
    snapshot_data: Dict[str, Any] = get_published_content(db)

    # Validate payload integrity before proceeding
    validate_snapshot_payload(snapshot_data)

    # Compute deterministic SHA-256 hash
    json_bytes = json.dumps(snapshot_data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    snapshot_hash = hashlib.sha256(json_bytes).hexdigest()

    # Query latest content version
    latest_version = db.query(ContentVersion).order_by(ContentVersion.version.desc()).first()

    # Idempotency check: if unchanged and not forced, return existing version
    if latest_version and latest_version.snapshot_hash == snapshot_hash and not force:
        logger.info(
            f"[SnapshotService] Snapshot hash unchanged ({snapshot_hash[:8]}..). "
            f"Reusing version {latest_version.version}."
        )
        return latest_version.version, snapshot_hash, False

    # Increment version in PostgreSQL
    version_record = ContentVersion(
        schema_version="1.0.0",
        snapshot_hash=snapshot_hash,
        created_by=admin_username,
    )
    db.add(version_record)
    db.flush()

    # Embed version metadata into snapshot
    snapshot_data["_meta"] = {
        "version": version_record.version,
        "hash": snapshot_hash,
        "generated_at": version_record.generated_at.isoformat(),
    }

    # Atomically write local snapshot to disk using a temporary file in the destination directory
    FRONTEND_SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp_fd, temp_path_str = tempfile.mkstemp(
        dir=str(FRONTEND_SNAPSHOT_PATH.parent),
        prefix="portfolio-content-",
        suffix=".tmp",
    )
    try:
        with os.fdopen(temp_fd, "w", encoding="utf-8") as f:
            json.dump(snapshot_data, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp_path_str, str(FRONTEND_SNAPSHOT_PATH))
        logger.info(
            f"[SnapshotService] Successfully wrote version {version_record.version} "
            f"atomically to {FRONTEND_SNAPSHOT_PATH}"
        )
    except Exception as e:
        if os.path.exists(temp_path_str):
            try:
                os.unlink(temp_path_str)
            except OSError:
                pass
        logger.error(f"[SnapshotService] Atomic write failed for snapshot: {e}")
        raise

    return version_record.version, snapshot_hash, True
