from fastapi import APIRouter
from app.api.v1.endpoints import auth, admin, cms, account, inquiries

api_v1_router = APIRouter()

# Mount auth routes under /auth
api_v1_router.include_router(auth.router, prefix="/auth", tags=["Admin Auth"])

# Mount stats under root of /api/admin
api_v1_router.include_router(admin.router, tags=["Admin Telemetry"])

# Mount CMS content management routes under /cms
api_v1_router.include_router(cms.router, prefix="/cms", tags=["CMS Content"])

# Mount Account management routes under /account
api_v1_router.include_router(account.router, prefix="/account", tags=["Admin Account"])

# Mount Inquiries management routes under /inquiries
api_v1_router.include_router(inquiries.router, prefix="/inquiries", tags=["Inquiries Admin"])
