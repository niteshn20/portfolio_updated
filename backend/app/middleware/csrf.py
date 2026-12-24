from typing import Optional
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
from app.core.config import settings
from app.core.security import (
    verify_session_token,
    verify_csrf_token,
    timing_safe_compare,
)

STATE_CHANGING_METHODS = {"POST", "PUT", "DELETE", "PATCH"}
# Endpoints that are verified via specific CSRF token flows
CSRF_PROTECTED_PATHS = {
    "/api/admin/auth/login",
    "/api/admin/auth/logout",
}


class CSRFMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, app_settings=None):
        super().__init__(app)
        self._settings = app_settings

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        active_settings = self._settings or settings
        if request.method in STATE_CHANGING_METHODS:
            # 1. Origin Header Validation
            origin = request.headers.get("origin")
            if origin:
                origin_normalized = origin.strip().rstrip("/")
                raw_origins = (
                    active_settings.CORS_ORIGINS
                    if isinstance(active_settings.CORS_ORIGINS, list)
                    else [active_settings.CORS_ORIGINS]
                )
                allowed_origins = set()
                for o in raw_origins:
                    normalized = str(o).strip().rstrip("/")
                    if normalized and normalized != "*":
                        allowed_origins.add(normalized)
                origin_valid = origin_normalized in allowed_origins
                # In development, accept localhost/127.0.0.1 on any port
                if not origin_valid and not active_settings.is_production:
                    from urllib.parse import urlparse
                    parsed = urlparse(origin_normalized)
                    if parsed.hostname in ("localhost", "127.0.0.1"):
                        origin_valid = True

                if not origin_valid:
                    return JSONResponse(
                        status_code=403,
                        content={"error": "CSRF verification failed: Untrusted origin."},
                    )

            # 2. CSRF Token Validation for protected state-changing endpoints
            is_csrf_protected = (
                request.url.path in CSRF_PROTECTED_PATHS
                or (
                    request.url.path.startswith("/api/admin/")
                    and request.url.path != "/api/admin/auth/csrf"
                )
            )

            if is_csrf_protected:
                header_token = request.headers.get("X-CSRF-Token")
                cookie_token = request.cookies.get(active_settings.CSRF_COOKIE_NAME)

                if not header_token or not cookie_token:
                    return JSONResponse(
                        status_code=403,
                        content={"error": "CSRF verification failed: Missing CSRF token."},
                    )

                # Constant-time comparison between cookie token and header token
                if not timing_safe_compare(header_token, cookie_token):
                    return JSONResponse(
                        status_code=403,
                        content={"error": "CSRF verification failed: Token mismatch."},
                    )

                # Determine expected session binding
                if request.url.path == "/api/admin/auth/login":
                    # Pre-authentication CSRF token validation
                    if not verify_csrf_token(header_token, expected_sid=None):
                        return JSONResponse(
                            status_code=403,
                            content={
                                "error": "CSRF verification failed: Invalid or expired pre-auth token."
                            },
                        )
                else:
                    # Authenticated endpoint (e.g. logout) -> bind to current session
                    session_token = request.cookies.get(active_settings.COOKIE_NAME)
                    session_payload = verify_session_token(session_token)
                    if not session_payload:
                        return JSONResponse(
                            status_code=401,
                            content={"error": "Unauthorized. Invalid or expired session."},
                        )

                    expected_sid = session_payload.get("sid")
                    if not verify_csrf_token(header_token, expected_sid=expected_sid):
                        return JSONResponse(
                            status_code=403,
                            content={
                                "error": "CSRF verification failed: Token not bound to active session."
                            },
                        )

        return await call_next(request)
