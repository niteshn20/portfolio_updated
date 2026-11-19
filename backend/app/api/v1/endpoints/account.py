from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_admin
from app.models.portfolio import AdminUser
from app.schemas.cms import ChangePasswordSchema
from app.core.security import verify_password, hash_password
from app.services.audit import log_action

router = APIRouter()


@router.post("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    payload: ChangePasswordSchema,
    db: Session = Depends(get_db),
    admin: Dict[str, Any] = Depends(get_current_admin),
):
    user = db.query(AdminUser).filter(AdminUser.username == admin["username"]).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin user record not found in database.",
        )

    # Verify current password
    if not verify_password(user.password_hash, payload.current_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )

    # Hash new password with Argon2id and persist
    user.password_hash = hash_password(payload.new_password)
    log_action(db, admin["username"], "admin_user", str(user.id), "CHANGE_PASSWORD", {})
    db.commit()

    return {"success": True, "message": "Admin password updated successfully."}
