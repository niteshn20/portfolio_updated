import re
import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


class ContactFormSchema(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    email: str = Field(..., min_length=5, max_length=255)
    subject: str = Field(..., min_length=2, max_length=255)
    message: str = Field(..., min_length=10, max_length=5000)
    website_hp: Optional[str] = Field(default=None, description="Honeypot field for bot detection")
    idempotency_key: Optional[str] = Field(default=None, max_length=64, description="Client idempotency key")

    @field_validator("name", "subject", "message")
    @classmethod
    def strip_and_check_non_empty(cls, v: str) -> str:
        trimmed = v.strip()
        if not trimmed:
            raise ValueError("Field cannot be empty or whitespace only")
        return trimmed

    @field_validator("name", "subject")
    @classmethod
    def reject_crlf(cls, v: str) -> str:
        if "\r" in v or "\n" in v:
            raise ValueError("Field cannot contain newline or carriage return characters")
        return v

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, v: str) -> str:
        trimmed = v.strip().lower()
        if not EMAIL_REGEX.match(trimmed) or len(trimmed) > 255:
            raise ValueError("Invalid email format")
        return trimmed


class ContactResponseSchema(BaseModel):
    success: bool
    message: str
    inquiry_id: str
    persisted: bool = True
    is_replay: bool = False


class InquiryResponseSchema(BaseModel):
    id: uuid.UUID
    name: str
    email: str
    subject: str
    message: str
    is_read: bool
    email_status: Optional[str] = None
    email_error: Optional[str] = None
    retry_count: Optional[int] = 0
    last_attempt_at: Optional[datetime] = None
    idempotency_key: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InquiryListResponseSchema(BaseModel):
    items: List[InquiryResponseSchema]
    total: int
    page: int
    per_page: int
    unread_count: int


class InquiryStatsResponseSchema(BaseModel):
    total: int
    unread: int
    read: int
    failed_email: Optional[int] = 0
