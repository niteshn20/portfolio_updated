from typing import Dict, Any
from pydantic import BaseModel


class MemoryUsage(BaseModel):
    rss: int
    vms: int


class SecurityFeatures(BaseModel):
    rateLimiting: bool
    timingSafeAuth: bool
    httpOnlyCookies: bool
    csrfProtection: bool


class ServerStatsResponse(BaseModel):
    status: str
    serverTime: str
    uptime: float
    pythonVersion: str
    memoryUsage: Dict[str, Any]
    features: Dict[str, bool]
