from typing import Optional
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1, max_length=200)


class LoginResponse(BaseModel):
    success: bool
    message: str
    csrf_token: str


class AuthMeResponse(BaseModel):
    authenticated: bool
    username: Optional[str] = None


class CsrfResponse(BaseModel):
    csrf_token: str


class MessageResponse(BaseModel):
    success: bool
    message: str
