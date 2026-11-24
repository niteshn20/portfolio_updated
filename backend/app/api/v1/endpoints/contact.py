import ipaddress
import math
import uuid
from typing import Optional, List, Union
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.core.rate_limit import contact_rate_limiter
from app.models.portfolio import Inquiry
from app.schemas.contact import ContactFormSchema, ContactResponseSchema

router = APIRouter()


def is_trusted_proxy(peer_ip: str, trusted_list: Union[List[str], str]) -> bool:
    """
    Check if the direct connection peer matches any configured trusted IP or CIDR network.
    Returns False if peer_ip is invalid/unknown or if trusted_list is empty.
    """
    if not peer_ip or peer_ip == "unknown" or not trusted_list:
        return False

    proxies = trusted_list if isinstance(trusted_list, list) else [trusted_list]
    if not proxies:
        return False

    try:
        peer_addr = ipaddress.ip_address(peer_ip)
    except ValueError:
        return False

    for trusted in proxies:
        trusted_str = str(trusted).strip()
        if not trusted_str:
            continue
        try:
            if "/" in trusted_str:
                if peer_addr in ipaddress.ip_network(trusted_str, strict=False):
                    return True
            else:
                if peer_addr == ipaddress.ip_address(trusted_str):
                    return True
        except ValueError:
            if peer_ip == trusted_str:
                return True

    return False


def get_client_ip(request: Request) -> str:
    """
    Extract client IP securely:
    - Forwarded headers (CF-Connecting-IP, X-Forwarded-For) are ONLY inspected if:
      1. settings.TRUST_PROXY_HEADERS is explicitly True, AND
      2. The direct connection peer (request.client.host) is explicitly matched in settings.TRUSTED_PROXIES.
    - If TRUSTED_PROXIES is empty or peer is untrusted, strictly returns request.client.host.
    - An empty TRUSTED_PROXIES list NEVER trusts headers.
    """
    direct_peer = request.client.host if request.client else "unknown"
    if settings.TRUST_PROXY_HEADERS and is_trusted_proxy(direct_peer, settings.TRUSTED_PROXIES):
        cf_ip = request.headers.get("cf-connecting-ip")
        if cf_ip and cf_ip.strip():
            return cf_ip.strip()
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded and forwarded.strip():
            return forwarded.split(",")[0].strip()

    return direct_peer


@router.post("/contact", response_model=ContactResponseSchema, status_code=status.HTTP_200_OK)
def submit_contact_form(
    payload: ContactFormSchema,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Public contact form submission endpoint (Database-Only Workflow).
    - Rate-limited to prevent abuse (5 attempts per 10 minutes per IP) with spoof-resistant extraction.
    - Honeypot protection against spam bots.
    - Idempotency key protection with atomic transaction handling against duplicate records.
    - Guaranteed database persistence as the single source of truth.
    - Returns success response only after confirmed PostgreSQL commit.
    """
    client_ip = get_client_ip(request)

    # 1. Rate Limiting Check
    is_allowed, retry_after = contact_rate_limiter.check_and_record(client_ip)
    if not is_allowed:
        minutes = math.ceil(retry_after / 60)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many submissions. Please wait {minutes} minute(s) before trying again, or use the direct email link.",
            headers={"Retry-After": str(retry_after)},
        )

    # 2. Honeypot Bot Trap (Silent drop)
    if payload.website_hp:
        return ContactResponseSchema(
            success=True,
            message="Your message has been submitted successfully.",
            inquiry_id="hp-accepted",
            persisted=True,
        )

    # 3. Idempotency Key Pre-check
    idempotency_key = request.headers.get("X-Idempotency-Key") or payload.idempotency_key
    if idempotency_key:
        idempotency_key = idempotency_key.strip()
        existing = (
            db.query(Inquiry)
            .filter(Inquiry.idempotency_key == idempotency_key)
            .first()
        )
        if existing:
            # Replay existing result without duplicating records
            return ContactResponseSchema(
                success=True,
                message="Your message has been submitted successfully.",
                inquiry_id=str(existing.id),
                persisted=True,
                is_replay=True,
            )

    # 4. Insert and commit into PostgreSQL (Single Source of Truth) with Concurrency Protection
    inquiry = Inquiry(
        name=payload.name,
        email=payload.email,
        subject=payload.subject,
        message=payload.message,
        idempotency_key=idempotency_key if idempotency_key else None,
        is_read=False,
    )

    try:
        db.add(inquiry)
        db.commit()
        db.refresh(inquiry)
    except IntegrityError:
        db.rollback()
        # Handle concurrent race condition: if another thread committed the same idempotency key
        if idempotency_key:
            existing = (
                db.query(Inquiry)
                .filter(Inquiry.idempotency_key == idempotency_key)
                .first()
            )
            if existing:
                return ContactResponseSchema(
                    success=True,
                    message="Your message has been submitted successfully.",
                    inquiry_id=str(existing.id),
                    persisted=True,
                    is_replay=True,
                )
        raise

    return ContactResponseSchema(
        success=True,
        message="Your message has been submitted successfully.",
        inquiry_id=str(inquiry.id),
        persisted=True,
        is_replay=False,
    )
