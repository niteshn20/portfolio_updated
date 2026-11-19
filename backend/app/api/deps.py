from typing import Optional, Dict, Any
from fastapi import Cookie, HTTPException, status
from app.core.config import settings
from app.core.security import verify_session_token


def get_current_admin(
    admin_session: Optional[str] = Cookie(None, alias=settings.COOKIE_NAME)
) -> Dict[str, Any]:
    """
    Dependency that enforces a valid, unexpired HttpOnly session cookie.
    Raises HTTP 401 if session is missing, invalid, or expired.
    """
    if not admin_session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized. No active session.",
        )

    payload = verify_session_token(admin_session)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized. Invalid or expired session.",
        )

    return payload
