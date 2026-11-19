import datetime
import os
import platform
import time
from typing import Dict, Any
from fastapi import APIRouter, Depends, Request
import psutil
from app.api.deps import get_current_admin
from app.schemas.admin import ServerStatsResponse

router = APIRouter()


@router.get("/stats", response_model=ServerStatsResponse)
def get_admin_stats(
    request: Request,
    current_admin: Dict[str, Any] = Depends(get_current_admin),
) -> ServerStatsResponse:
    """
    Protected telemetry endpoint for the Admin CMS Dashboard.
    Guarded by HttpOnly session cookie validation.
    Strictly excludes environment variables, secrets, paths, and internal credentials.
    """
    start_time = getattr(request.app.state, "start_time", time.time())
    uptime_seconds = round(time.time() - start_time, 2)

    # Process memory metrics via psutil
    try:
        proc = psutil.Process(os.getpid())
        mem_info = proc.memory_info()
        memory_usage = {
            "rss": mem_info.rss,
            "vms": mem_info.vms,
        }
    except Exception:
        memory_usage = {"rss": 0, "vms": 0}

    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()

    return ServerStatsResponse(
        status="online",
        serverTime=now_iso,
        uptime=uptime_seconds,
        pythonVersion=platform.python_version(),
        memoryUsage=memory_usage,
        features={
            "rateLimiting": True,
            "timingSafeAuth": True,
            "httpOnlyCookies": True,
            "csrfProtection": True,
        },
    )
