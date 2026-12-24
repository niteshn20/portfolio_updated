import logging
import re
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import Settings, settings
from app.middleware.csrf import CSRFMiddleware
from app.api.v1.router import api_v1_router
from app.api.v1.endpoints import portfolio, contact

logger = logging.getLogger("app.error")


class InnerExceptionMiddleware:
    """
    ASGI middleware placed inside CORSMiddleware so unhandled exceptions return a
    sanitized 500 JSONResponse while still receiving CORS headers for allowed origins.
    """

    def __init__(self, app, app_settings: Settings = settings) -> None:
        self.app = app
        self.settings = app_settings

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        response_started = False

        async def send_wrapper(message):
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception as exc:
            if response_started:
                raise
            # Log strictly sanitized metadata: method, control-char-free path (no query string), and exception class
            raw_path = str(scope.get("path", ""))
            safe_path = re.sub(r"[\x00-\x1f\x7f]", "", raw_path)
            logger.error(
                "Unhandled request exception method=%s path=%s exception_class=%s",
                scope.get("method", "UNKNOWN"),
                safe_path,
                type(exc).__name__,
            )
            content = (
                {"error": "An internal server error occurred."}
                if self.settings.is_production
                else {"error": str(exc)}
            )
            response = JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content=content,
            )
            await response(scope, receive, send)


def _resolve_allowed_origins(app_settings: Settings) -> list[str]:
    raw_origins = (
        app_settings.CORS_ORIGINS
        if isinstance(app_settings.CORS_ORIGINS, list)
        else [app_settings.CORS_ORIGINS]
    )
    cleaned: list[str] = []
    for origin in raw_origins:
        normalized = str(origin).strip().rstrip("/")
        if normalized and normalized != "*":
            cleaned.append(normalized)
    return cleaned


def create_app(app_settings: Settings = settings) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app_instance: FastAPI):
        # Validate critical production configuration before accepting requests
        app_settings.validate_production_security()
        app_settings.validate_production_database(is_process_env=(app_settings is settings))
        app_settings.validate_production_storage()
        yield

    application = FastAPI(
        title="Portfolio Backend API",
        version="1.0.0",
        docs_url="/docs" if not app_settings.is_production else None,
        redoc_url=None,
        lifespan=lifespan,
    )

    # Record application boot time for uptime metrics
    application.state.start_time = time.time()

    # Middleware execution order (outermost -> innermost; add_middleware inserts at index 0):
    # 1. CORSMiddleware (outermost) -> attaches CORS headers to normal & error responses
    # 2. InnerExceptionMiddleware -> converts unhandled errors into 500 JSON inside CORS
    # 3. CSRFMiddleware (innermost) -> validates Origin and CSRF tokens
    application.add_middleware(CSRFMiddleware, app_settings=app_settings)
    application.add_middleware(InnerExceptionMiddleware, app_settings=app_settings)

    allowed_origins = _resolve_allowed_origins(app_settings)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_origin_regex=r"^http://(localhost|127\.0\.0\.1)(:\d+)?$" if not app_settings.is_production else None,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["Retry-After"],
    )

    # Mount API Routers
    application.include_router(api_v1_router, prefix="/api/admin")
    application.include_router(portfolio.router, prefix="/api/portfolio", tags=["Public Portfolio"])
    application.include_router(contact.router, prefix="/api/portfolio", tags=["Public Contact"])

    @application.get("/health", tags=["Health"])
    def health_check() -> dict:
        """Public healthcheck for deployment probes."""
        return {"status": "ok", "environment": app_settings.ENVIRONMENT}

    @application.exception_handler(Exception)
    async def global_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
        """Fallback handler to prevent internal trace leakage in production."""
        if app_settings.is_production:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={"error": "An internal server error occurred."},
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": str(exc)},
        )

    return application


app = create_app()
