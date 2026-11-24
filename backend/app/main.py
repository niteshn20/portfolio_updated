import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.middleware.csrf import CSRFMiddleware
from app.api.v1.router import api_v1_router
from app.api.v1.endpoints import portfolio, contact


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Validate critical production configuration
    settings.validate_production_storage()
    yield


app = FastAPI(
    title="Portfolio Backend API",
    version="1.0.0",
    docs_url="/docs" if not settings.is_production else None,
    redoc_url=None,
    lifespan=lifespan,
)

# Record application boot time for uptime metrics
app.state.start_time = time.time()

# 1. CORS Configuration (Explicit origins, credentials permitted)
allowed_origins = (
    settings.CORS_ORIGINS
    if isinstance(settings.CORS_ORIGINS, list)
    else [settings.CORS_ORIGINS]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1)(:\d+)?$" if not settings.is_production else None,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["Retry-After"],
)

# 2. CSRF & Origin Validation Middleware
app.add_middleware(CSRFMiddleware)

# 3. Mount API Routers
app.include_router(api_v1_router, prefix="/api/admin")
app.include_router(portfolio.router, prefix="/api/portfolio", tags=["Public Portfolio"])
app.include_router(contact.router, prefix="/api/portfolio", tags=["Public Contact"])


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    """Public healthcheck for deployment probes."""
    return {"status": "ok", "environment": settings.ENVIRONMENT}


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    """Fallback handler to prevent internal trace leakage in production."""
    if settings.is_production:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "An internal server error occurred."},
        )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": str(exc)},
    )
