from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.cms_meta import AuditLog


def log_action(
    db: Session,
    admin_username: str,
    resource_type: str,
    resource_id: str,
    action: str,
    metadata: Optional[Dict[str, Any]] = None,
) -> AuditLog:
    """Records an immutable audit entry for any administrative state mutation."""
    audit_entry = AuditLog(
        admin_username=admin_username,
        resource_type=resource_type,
        resource_id=str(resource_id),
        action=action,
        change_metadata=metadata or {},
    )
    db.add(audit_entry)
    db.flush()
    return audit_entry
