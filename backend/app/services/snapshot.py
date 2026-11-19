import hashlib
import json
from pathlib import Path
from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.api.v1.endpoints.portfolio import get_published_content
from app.models.cms_meta import ContentVersion

FRONTEND_SNAPSHOT_PATH = (
    Path(__file__).resolve().parent.parent.parent.parent
    / "frontend"
    / "src"
    / "data"
    / "portfolio-content.json"
)


def generate_and_commit_snapshot(db: Session, admin_username: str) -> Tuple[int, str]:
    """
    1. Extracts full published portfolio content from PostgreSQL.
    2. Calculates deterministic SHA-256 digest of payload.
    3. Increments and persists ContentVersion in PostgreSQL.
    4. Writes local bundled snapshot to frontend/src/data/portfolio-content.json.
    5. Returns (new_version, hash).
    """
    snapshot_data: Dict[str, Any] = get_published_content(db)

    # Compute deterministic SHA-256 hash
    json_bytes = json.dumps(snapshot_data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    snapshot_hash = hashlib.sha256(json_bytes).hexdigest()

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

    # Write local fallback snapshot to disk
    try:
        FRONTEND_SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(FRONTEND_SNAPSHOT_PATH, "w", encoding="utf-8") as f:
            json.dump(snapshot_data, f, indent=2)
    except Exception as e:
        print(f"[SnapshotService] Warning: Could not write local snapshot: {e}")

    return version_record.version, snapshot_hash
