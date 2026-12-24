import math
from typing import Optional
from fastapi import APIRouter, Request, Response, Cookie, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.security import (
    timing_safe_compare,
    create_session_token,
    verify_session_token,
    create_preauth_csrf_token,
    create_session_bound_csrf_token,
    verify_password,
)
from app.core.rate_limit import rate_limiter
from app.db.session import get_db
from app.models.portfolio import AdminUser
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    AuthMeResponse,
    CsrfResponse,
    MessageResponse,
)

router = APIRouter()


def get_client_ip(request: Request) -> str:
    """Extracts client IP considering standard reverse-proxy headers."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "127.0.0.1"


@router.get("/csrf", response_model=CsrfResponse)
def get_csrf_token(
    response: Response,
    admin_session: Optional[str] = Cookie(None, alias=settings.COOKIE_NAME),
) -> CsrfResponse:
    """
    Issues a CSRF token.
    If an authenticated session exists, the token is bound to that session's SID.
    Otherwise, issues an ephemeral pre-auth token for the login endpoint.
    """
    session_payload = verify_session_token(admin_session) if admin_session else None
    if session_payload and "sid" in session_payload:
        token = create_session_bound_csrf_token(session_payload["sid"])
    else:
        token = create_preauth_csrf_token()

    # Readable cookie for frontend JavaScript to extract & transmit via header
    response.set_cookie(
        key=settings.CSRF_COOKIE_NAME,
        value=token,
        max_age=settings.SESSION_DURATION_SECONDS,
        path="/",
        samesite=settings.cookie_samesite,
        secure=settings.cookie_secure,
        httponly=False,
    )

    return CsrfResponse(csrf_token=token)


@router.post("/login", response_model=LoginResponse)
def login(
    request: Request,
    response: Response,
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """
    Admin authentication endpoint.
    Protected by rate limiting, Origin checks, pre-auth CSRF validation,
    Argon2id database password verification, and timing-safe fallback.
    """
    client_ip = get_client_ip(request)

    # 1. Rate Limiting Check
    is_allowed, retry_after = rate_limiter.check_and_record(client_ip)
    if not is_allowed:
        minutes = math.ceil(retry_after / 60)
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            headers={"Retry-After": str(retry_after)},
            content={
                "error": f"Too many failed attempts. Account temporarily locked for {minutes} minutes."
            },
        )

    # 2. Database verification (Argon2id); plaintext env fallback strictly disabled in production
    authenticated_user = None
    try:
        db_user = db.query(AdminUser).filter(AdminUser.username == payload.username.strip()).first()
        if db_user:
            if db_user.is_active and verify_password(db_user.password_hash, payload.password):
                authenticated_user = db_user.username
    except Exception:
        # Never fall back to hardcoded credentials on DB errors in production
        if settings.is_production:
            authenticated_user = None

    if not authenticated_user and not settings.is_production:
        # Local-development-only fallback against configured ADMIN_USERNAME / ADMIN_PASSWORD
        user_matches = timing_safe_compare(payload.username.strip(), settings.ADMIN_USERNAME)
        pass_matches = timing_safe_compare(payload.password, settings.ADMIN_PASSWORD)
        if user_matches and pass_matches:
            authenticated_user = settings.ADMIN_USERNAME

    if authenticated_user:
        # Success: Clear rate-limiting records for this IP
        rate_limiter.reset(client_ip)

        # Issue new session token
        session_token = create_session_token(authenticated_user)
        session_payload = verify_session_token(session_token)
        sid = session_payload["sid"] if session_payload else "auth"

        # Issue rotated, session-bound CSRF token
        new_csrf_token = create_session_bound_csrf_token(sid)

        # Set HttpOnly Session Cookie
        response.set_cookie(
            key=settings.COOKIE_NAME,
            value=session_token,
            max_age=settings.SESSION_DURATION_SECONDS,
            path="/",
            samesite=settings.cookie_samesite,
            secure=settings.cookie_secure,
            httponly=True,
        )

        # Set Rotated CSRF Cookie (Readable)
        response.set_cookie(
            key=settings.CSRF_COOKIE_NAME,
            value=new_csrf_token,
            max_age=settings.SESSION_DURATION_SECONDS,
            path="/",
            samesite=settings.cookie_samesite,
            secure=settings.cookie_secure,
            httponly=False,
        )

        return LoginResponse(
            success=True,
            message="Authenticated successfully",
            csrf_token=new_csrf_token,
        )

    # Failure: Generic error message, attempt was already recorded in rate limiter
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"error": "Wrong username or password."},
    )


@router.get("/me", response_model=AuthMeResponse)
def check_auth(
    admin_session: Optional[str] = Cookie(None, alias=settings.COOKIE_NAME)
) -> AuthMeResponse:
    """
    Verifies active session cookie.
    Returns HTTP 200 with authenticated: false when unauthenticated,
    avoiding noisy 401 console errors on initial public page loads.
    Protected API endpoints (e.g. /api/admin/stats) still strictly return 401.
    """
    if not admin_session:
        return AuthMeResponse(authenticated=False, username=None)

    payload = verify_session_token(admin_session)
    if not payload:
        return AuthMeResponse(authenticated=False, username=None)

    return AuthMeResponse(authenticated=True, username=payload.get("username", "Admin"))


@router.post("/logout", response_model=MessageResponse)
def logout(response: Response) -> MessageResponse:
    """Invalidates session by clearing both session and CSRF cookies."""
    response.delete_cookie(
        key=settings.COOKIE_NAME,
        path="/",
        samesite=settings.cookie_samesite,
        secure=settings.cookie_secure,
        httponly=True,
    )
    response.delete_cookie(
        key=settings.CSRF_COOKIE_NAME,
        path="/",
        samesite=settings.cookie_samesite,
        secure=settings.cookie_secure,
        httponly=False,
    )

    return MessageResponse(success=True, message="Logged out successfully")
