import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Optional, Dict, Any
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from app.core.config import settings

_pwd_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    """Hashes a password using Argon2id."""
    return _pwd_hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    """Verifies a password against an Argon2id hash."""
    try:
        return _pwd_hasher.verify(password_hash, password)
    except (VerifyMismatchError, Exception):
        return False

MAX_TOKEN_LENGTH = 512
CLOCK_SKEW_TOLERANCE_SECONDS = 60


def timing_safe_compare(val1: str, val2: str) -> bool:
    """
    Timing-safe string comparison using SHA-256 pre-hashing.
    Pre-hashing guarantees identical buffer lengths for hmac.compare_digest,
    eliminating timing side-channels and length leakage.
    """
    if not val1 or not val2:
        return False
    hash1 = hashlib.sha256(val1.encode("utf-8")).digest()
    hash2 = hashlib.sha256(val2.encode("utf-8")).digest()
    return hmac.compare_digest(hash1, hash2)


def base64url_encode(data: bytes) -> str:
    """Encodes bytes to Base64URL string without padding."""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def base64url_decode(s: str) -> Optional[bytes]:
    """Strictly decodes Base64URL string, returning None if malformed."""
    try:
        # Add required padding
        rem = len(s) % 4
        if rem > 0:
            s += "=" * (4 - rem)
        return base64.urlsafe_b64decode(s.encode("ascii"))
    except Exception:
        return None


def create_session_token(username: str, duration_seconds: Optional[int] = None) -> str:
    """
    Creates an HMAC-SHA256 cryptographically signed session token.
    Token structure: base64url(payload).base64url(signature)
    """
    duration = duration_seconds or settings.SESSION_DURATION_SECONDS
    now = int(time.time())
    sid = secrets.token_hex(16)

    payload: Dict[str, Any] = {
        "username": username,
        "iat": now,
        "exp": now + duration,
        "sid": sid,
    }

    payload_json = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    payload_b64 = base64url_encode(payload_json)

    secret = settings.SESSION_SECRET.encode("utf-8")
    signature = hmac.new(secret, payload_b64.encode("ascii"), hashlib.sha256).digest()
    signature_b64 = base64url_encode(signature)

    return f"{payload_b64}.{signature_b64}"


def verify_session_token(token: Optional[str]) -> Optional[Dict[str, Any]]:
    """
    Strictly verifies an HMAC-SHA256 session token.
    Enforces signature check BEFORE payload parsing, length bounds, type checks,
    clock-skew tolerances, and expiration rules.
    """
    if not token or not isinstance(token, str):
        return None

    if len(token) > MAX_TOKEN_LENGTH:
        return None

    parts = token.split(".")
    if len(parts) != 2:
        return None

    payload_b64, signature_b64 = parts
    if not payload_b64 or not signature_b64:
        return None

    # 1. Verify HMAC-SHA256 signature BEFORE deserializing payload
    secret = settings.SESSION_SECRET.encode("utf-8")
    expected_sig = hmac.new(secret, payload_b64.encode("ascii"), hashlib.sha256).digest()
    actual_sig = base64url_decode(signature_b64)

    if actual_sig is None:
        return None

    if not hmac.compare_digest(expected_sig, actual_sig):
        return None

    # 2. Decode and parse payload JSON
    payload_raw = base64url_decode(payload_b64)
    if payload_raw is None:
        return None

    try:
        payload = json.loads(payload_raw.decode("utf-8"))
    except Exception:
        return None

    if not isinstance(payload, dict):
        return None

    # 3. Validate payload schema & types
    username = payload.get("username")
    iat = payload.get("iat")
    exp = payload.get("exp")
    sid = payload.get("sid")

    if not isinstance(username, str) or not username:
        return None
    if not isinstance(iat, int) or not isinstance(exp, int):
        return None
    if not isinstance(sid, str) or not sid:
        return None

    # 4. Enforce username restriction
    if not timing_safe_compare(username, settings.ADMIN_USERNAME):
        return None

    # 5. Timestamp validation: clock-skew and duration
    now = int(time.time())
    if iat > now + CLOCK_SKEW_TOLERANCE_SECONDS:
        # Issued too far in the future
        return None

    if exp <= iat:
        return None

    if exp - iat > settings.SESSION_DURATION_SECONDS + CLOCK_SKEW_TOLERANCE_SECONDS:
        return None

    if now >= exp:
        # Expired
        return None

    return payload


# --- CSRF Token Generation & Verification ---

def create_preauth_csrf_token() -> str:
    """Generates an unauthenticated pre-login CSRF token."""
    nonce = secrets.token_hex(16)
    iat = int(time.time())
    raw_to_sign = f"preauth:{nonce}:{iat}".encode("utf-8")
    secret = settings.SESSION_SECRET.encode("utf-8")
    sig = base64url_encode(hmac.new(secret, raw_to_sign, hashlib.sha256).digest())
    return f"preauth.{nonce}.{iat}.{sig}"


def create_session_bound_csrf_token(sid: str) -> str:
    """Generates a CSRF token bound to an active session ID."""
    nonce = secrets.token_hex(16)
    iat = int(time.time())
    raw_to_sign = f"auth:{sid}:{nonce}:{iat}".encode("utf-8")
    secret = settings.SESSION_SECRET.encode("utf-8")
    sig = base64url_encode(hmac.new(secret, raw_to_sign, hashlib.sha256).digest())
    return f"auth.{sid}.{nonce}.{iat}.{sig}"


def verify_csrf_token(token: Optional[str], expected_sid: Optional[str] = None) -> bool:
    """
    Verifies a CSRF token against cryptographic signature and session binding.
    If expected_sid is None, verifies as pre-auth token.
    If expected_sid is provided, verifies session binding.
    """
    if not token or not isinstance(token, str) or len(token) > MAX_TOKEN_LENGTH:
        return False

    parts = token.split(".")
    secret = settings.SESSION_SECRET.encode("utf-8")
    now = int(time.time())

    if expected_sid is None:
        # Pre-auth format: preauth.<nonce>.<iat>.<sig>
        if len(parts) != 4 or parts[0] != "preauth":
            return False
        _, nonce, iat_str, sig = parts
        try:
            iat = int(iat_str)
        except ValueError:
            return False

        if now - iat > settings.PREAUTH_CSRF_DURATION_SECONDS or iat > now + CLOCK_SKEW_TOLERANCE_SECONDS:
            return False

        raw_to_sign = f"preauth:{nonce}:{iat}".encode("utf-8")
        expected_sig = base64url_encode(hmac.new(secret, raw_to_sign, hashlib.sha256).digest())
        return hmac.compare_digest(expected_sig, sig)

    else:
        # Authenticated format: auth.<sid>.<nonce>.<iat>.<sig>
        if len(parts) != 5 or parts[0] != "auth":
            return False
        _, sid, nonce, iat_str, sig = parts
        if not hmac.compare_digest(sid, expected_sid):
            return False

        try:
            iat = int(iat_str)
        except ValueError:
            return False

        if now - iat > settings.SESSION_DURATION_SECONDS + CLOCK_SKEW_TOLERANCE_SECONDS:
            return False

        raw_to_sign = f"auth:{sid}:{nonce}:{iat}".encode("utf-8")
        expected_sig = base64url_encode(hmac.new(secret, raw_to_sign, hashlib.sha256).digest())
        return hmac.compare_digest(expected_sig, sig)
