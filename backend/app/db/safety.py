"""
Database Safety Validator Module for Alembic Migrations and Administrative Operations.

Enforces strict, fail-closed safety checks to prevent:
1. Accidental migration or administrative modification of production databases during local development/tests.
2. Silent fallback to the local development database ('portfolio') during production migrations.
3. Accidental modification of the isolated test database ('portfolio_test') during dev or prod operations.
4. Credential leakage in error messages and logs.
"""

import os
import re
from typing import Optional, Dict, Any
from urllib.parse import urlsplit, urlunsplit, parse_qs, parse_qsl, urlencode, unquote

# ---------------------------------------------------------------------------
# Verified Render PostgreSQL Hostname Patterns
# ---------------------------------------------------------------------------
# External Render PostgreSQL endpoints:
# Examples:
#   - dpg-c371234567-a.oregon-postgres.render.com
#   - dpg-abc12345.frankfurt-postgres.render.com
#   - dpg-c1234567-a.render.com
# Strictly rejects:
#   - .onrender.com (Render Web Services)
#   - fake-render.com
#   - apex render.com
#   - non-dpg identifiers
RENDER_EXTERNAL_HOST_REGEX = re.compile(
    r"^dpg-[a-zA-Z0-9]+(-[a-zA-Z0-9]+)*(\.[a-zA-Z0-9-]+-postgres)?\.render\.com$",
    re.IGNORECASE,
)

# Internal Render PostgreSQL endpoints (Render Private Network):
# Examples:
#   - dpg-c1234567-a.internal
#   - dpg-c1234567-a.render.internal
#   - dpg-c1234567-a (bare cluster hostname)
# Strictly rejects:
#   - arbitrary .internal hosts (e.g. some-random.internal, unrelated.internal)
#   - corporate.internal
RENDER_INTERNAL_HOST_REGEX = re.compile(
    r"^dpg-[a-zA-Z0-9]+(-[a-zA-Z0-9]+)*(\.(render\.)?internal)?$",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Verified Supabase PostgreSQL Hostname Patterns
# ---------------------------------------------------------------------------
# Direct connection endpoint:
# Format: db.<project-ref>.supabase.co (Port 5432, User: postgres)
SUPABASE_DIRECT_HOST_REGEX = re.compile(
    r"^db\.([a-zA-Z0-9_-]+)\.supabase\.co$",
    re.IGNORECASE,
)

# Shared session pooler endpoint:
# Format: aws-<index>-<region>.pooler.supabase.com (Port 5432, User: postgres.<project-ref>)
SUPABASE_POOLER_HOST_REGEX = re.compile(
    r"^aws-[0-9]+-[a-zA-Z0-9-]+\.pooler\.supabase\.com$",
    re.IGNORECASE,
)

# Supabase project reference format: strictly 20 lowercase alphabetic characters
SUPABASE_PROJECT_REF_REGEX = re.compile(
    r"^[a-z]{20}$"
)

LOCAL_LOOPBACK_HOSTS = (
    "localhost",
    "127.0.0.1",
    "::1",
    "[::1]",
    "0.0.0.0",
)

# ---------------------------------------------------------------------------
# SQLSTATE Extraction and Keyword Validation (SEC-01)
# ---------------------------------------------------------------------------
RESERVED_SQL_KEYWORDS = {
    "WHERE", "SELECT", "TABLE", "ORDER", "GROUP", "LIMIT", "INDEX",
    "UNION", "ALTER", "MERGE", "COUNT", "RESET", "INNER", "OUTER",
    "RIGHT", "FETCH", "CHECK", "GRANT", "BEGIN", "CLOSE", "HAVING",
}

# Anchored SQLSTATE pattern: strictly requires 'SQLSTATE' (or 'pgcode') keyword followed by a 5-char code
SQLSTATE_REGEX = re.compile(
    r'\b(?:SQLSTATE[:\s]+|pgcode[=:\s]+[\'"]?)([0-9A-Z]{5})\b',
    re.IGNORECASE,
)

def extract_sqlstate(msg: str) -> Optional[str]:
    """
    Extracts and validates a PostgreSQL SQLSTATE code from exception text.
    Strictly requires an explicit 'SQLSTATE' context and rejects ordinary SQL keywords.
    """
    if not msg:
        return None
    match = SQLSTATE_REGEX.search(str(msg))
    if match:
        code = match.group(1).upper()
        if code not in RESERVED_SQL_KEYWORDS:
            return code
    return None

# ---------------------------------------------------------------------------
# Sensitive Query Parameter Keys (SEC-04)
# ---------------------------------------------------------------------------
SENSITIVE_QUERY_KEY_SUBSTRINGS = (
    "password",
    "passwd",
    "token",
    "access_token",
    "refresh_token",
    "secret",
    "api_key",
    "apikey",
    "key",
)

def sanitize_query_string(query_str: str) -> str:
    """
    Masks values of sensitive query parameters in database connection URLs.
    Preserves non-sensitive parameters (sslmode, application_name, connect_timeout).
    """
    if not query_str:
        return ""
    try:
        pairs = parse_qsl(query_str, keep_blank_values=True)
        sanitized_pairs = []
        for k, v in pairs:
            k_lower = k.lower()
            is_sensitive = any(s in k_lower for s in SENSITIVE_QUERY_KEY_SUBSTRINGS)
            if is_sensitive and v:
                sanitized_pairs.append((k, "***"))
            else:
                sanitized_pairs.append((k, v))
        return urlencode(sanitized_pairs, safe="*")
    except Exception:
        return ""


class DatabaseSafetyError(RuntimeError):
    """Base class for database safety violations."""
    pass


class ProductionDatabaseSafetyError(DatabaseSafetyError):
    """Raised when a production database configuration fails safety validation."""
    pass


class DevelopmentDatabaseSafetyError(DatabaseSafetyError):
    """Raised when a development database configuration fails safety validation."""
    pass


class MigrationSafetyError(DatabaseSafetyError):
    """Raised when Alembic migration mode or arguments violate safety rules."""
    pass


def sanitize_db_url(url: Optional[str]) -> str:
    """
    Masks credentials in a database connection URL for safe logging and error reporting.
    Handles percent-encoded credentials (%40, %3A, %2F, %25, %23), reserved symbols,
    short passwords (1-2 characters), sensitive query parameters (token, secret, key, password),
    and URLs with no password or no username.
    Example: postgresql://user:secret@host:5432/db?token=sec -> postgresql://user:***@host:5432/db?token=***
    """
    if not url:
        return "<empty-url>"
    try:
        raw_str = str(url).strip()
        parsed = urlsplit(raw_str)
        if not parsed.scheme or not parsed.netloc:
            return "<invalid-url>"

        # Parse netloc directly by splitting on delimiter positions
        if "@" in parsed.netloc:
            userinfo, hostport = parsed.netloc.rsplit("@", 1)
            if ":" in userinfo:
                user, _ = userinfo.split(":", 1)
                new_netloc = f"{user}:***@{hostport}"
            else:
                new_netloc = f"{userinfo}@{hostport}"
        else:
            new_netloc = parsed.netloc

        # Sanitize sensitive query parameters (SEC-04)
        sanitized_query = sanitize_query_string(parsed.query) if parsed.query else ""

        return urlunsplit((parsed.scheme, new_netloc, parsed.path, sanitized_query, parsed.fragment))
    except Exception:
        return "<sanitized-url>"


def sanitize_error_message(msg: str, raw_url: Optional[str] = None, is_production: bool = False) -> str:
    """
    Sanitizes raw passwords and unmasked connection strings from error messages and tracebacks.

    If is_production is True (SEC-01):
        Returns a predefined generic error message with only a validated SQLSTATE code if present,
        completely suppressing raw SQL statements, schema names, driver text, and connection details.
    If is_production is False (development/testing):
        Preserves useful diagnostic details while masking credentials and embedded URLs.
    """
    if not msg:
        if is_production:
            return "Production database migration failed. Check secure server-side diagnostics."
        return ""

    # Always extract validated SQLSTATE code first (strictly anchored, rejects SQL keywords)
    sqlstate = extract_sqlstate(msg)

    # In production mode: Enforce strict information disclosure prevention
    if is_production:
        if sqlstate:
            return f"Production database migration failed [SQLSTATE: {sqlstate}]. Check secure server-side diagnostics."
        return "Production database migration failed. Check secure server-side diagnostics."

    try:
        # Development mode sanitization:
        # Pass 1: Global regex masking of all embedded database connection URLs
        cleaned = re.sub(
            r'([a-zA-Z0-9+_-]+://[^:\s@\'"]+):([^@\s\'"]+)@',
            r'\1:***@',
            str(msg),
        )

        # Pass 2: Extract password from raw_url (if provided) and mask both encoded and decoded forms
        if raw_url:
            try:
                parsed = urlsplit(str(raw_url).strip())
                raw_pw = None
                if "@" in parsed.netloc:
                    userinfo, _ = parsed.netloc.rsplit("@", 1)
                    if ":" in userinfo:
                        _, raw_pw = userinfo.split(":", 1)

                if raw_pw:
                    decoded_pw = unquote(raw_pw)
                    passwords_to_mask = {raw_pw, decoded_pw}

                    for pw in passwords_to_mask:
                        if not pw:
                            continue
                        if len(pw) >= 4:
                            cleaned = cleaned.replace(pw, "***")
                        else:
                            # Short passwords (1-3 chars): context-bounded replacement with word-boundary lookahead
                            pattern = rf"(password\s+['\"]?){re.escape(pw)}(?![\w])(['\"]?)"
                            cleaned = re.sub(pattern, r"\1***\2", cleaned, flags=re.IGNORECASE)
                            pattern_with = rf"(with password\s+['\"]?){re.escape(pw)}(?![\w])(['\"]?)"
                            cleaned = re.sub(pattern_with, r"\1***\2", cleaned, flags=re.IGNORECASE)
            except Exception:
                pass

        # Pass 3: Driver phrase fallback pattern for password disclosures
        cleaned = re.sub(
            r'(password authentication failed for user [^\s]+ with password\s+)([^\s\',]+)',
            r'\1***',
            cleaned,
            flags=re.IGNORECASE,
        )
        cleaned = re.sub(
            r'(password\s+[\'"]?)([^\s\'"]+)([\'"]?\s+(?:was rejected|authentication failed))',
            r'\1***\3',
            cleaned,
            flags=re.IGNORECASE,
        )

        # Pass 4: Safe SQLSTATE tagging for development if present and not already formatted
        if sqlstate and "SQLSTATE" not in cleaned:
            cleaned = f"{cleaned} [SQLSTATE {sqlstate}]"

        return cleaned
    except Exception:
        # Fail-closed generic message if anything unexpected occurs during sanitization
        return "Database connection error occurred [sanitized: exception details suppressed]"


def validate_production_database_safety(url: Optional[str], is_process_env: bool = True) -> None:
    """
    Strict fail-closed validator for production database targets.
    Must be called before running production Alembic migrations or bootstrapping a production admin.

    Requirements:
    1. URL must not be empty.
    2. URL must originate explicitly from process environment when is_process_env is True.
    3. Hostname must NOT be localhost or loopback.
    4. Database name must NOT be 'portfolio' (dev) or 'portfolio_test' (test).
    5. Database name must NOT contain 'test'.
    6. Hostname must NOT be a Render Web Service domain (.onrender.com).
    7. Hostname must match verified Render PostgreSQL endpoint patterns.
    8. External Render hosts (*.render.com) MUST require sslmode=require (or verify-ca / verify-full).
    9. Internal hosts (*.internal, *.render.internal, bare dpg-*) do not mandate sslmode.
    """
    if not url or not str(url).strip():
        raise ProductionDatabaseSafetyError(
            "Production safety violation: DATABASE_URL is not set or empty. "
            "A non-empty DATABASE_URL must be explicitly provided in the process environment."
        )

    url_str = str(url).strip()

    if is_process_env:
        proc_url = os.environ.get("DATABASE_URL", "").strip()
        if not proc_url:
            raise ProductionDatabaseSafetyError(
                "Production safety violation: DATABASE_URL is missing from process environment (os.environ). "
                "Production operations must not fall back to .env or default settings."
            )

    try:
        parsed = urlsplit(url_str)
    except Exception as exc:
        raise ProductionDatabaseSafetyError(
            f"Production safety violation: Invalid database URL format: {type(exc).__name__}"
        ) from None

    host = (parsed.hostname or "").strip().lower()
    if not host:
        raise ProductionDatabaseSafetyError(
            "Production safety violation: Database URL is missing a valid hostname."
        )

    # 3. Reject localhost / loopback
    if host in LOCAL_LOOPBACK_HOSTS or host.startswith("127.") or host == "0.0.0.0":
        raise ProductionDatabaseSafetyError(
            f"Production safety violation: Target hostname '{host}' is a local loopback address. "
            "Production operations must never target localhost or loopback."
        )

    # Extract database name from path (e.g., '/portfolio_prod' -> 'portfolio_prod')
    db_name = (parsed.path or "").strip().lstrip("/").lower()
    if not db_name:
        raise ProductionDatabaseSafetyError(
            "Production safety violation: Database URL is missing a target database name."
        )

    # 6. Reject Render Web Service domains (.onrender.com)
    if host.endswith(".onrender.com") or host == "onrender.com":
        raise ProductionDatabaseSafetyError(
            f"Production safety violation: Hostname '{host}' is a Render Web Service domain, not a PostgreSQL endpoint."
        )

    # 7. Approved host validation using exact Render and Supabase patterns
    is_render_external = bool(RENDER_EXTERNAL_HOST_REGEX.match(host))
    is_render_internal = bool(RENDER_INTERNAL_HOST_REGEX.match(host))
    supabase_direct_match = SUPABASE_DIRECT_HOST_REGEX.match(host)
    supabase_pooler_match = SUPABASE_POOLER_HOST_REGEX.match(host)
    is_supabase = bool(supabase_direct_match or supabase_pooler_match)

    if not (is_render_internal or is_render_external or is_supabase):
        raise ProductionDatabaseSafetyError(
            f"Production safety violation: Hostname '{host}' does not belong to an approved production host "
            "(verified Render PostgreSQL or Supabase endpoint)."
        )

    # Validate Supabase-specific identity, port, and username requirements
    if is_supabase:
        project_ref = os.environ.get("SUPABASE_PROJECT_REF", "").strip()
        if not project_ref:
            try:
                from app.core.config import settings
                project_ref = (getattr(settings, "SUPABASE_PROJECT_REF", None) or "").strip()
            except Exception:
                pass

        if not project_ref:
            raise ProductionDatabaseSafetyError(
                "Production safety violation: SUPABASE_PROJECT_REF configuration is required "
                "when targeting a Supabase production database."
            )

        if not SUPABASE_PROJECT_REF_REGEX.match(project_ref):
            raise ProductionDatabaseSafetyError(
                f"Production safety violation: Invalid SUPABASE_PROJECT_REF format '{project_ref}'. "
                "Expected exactly 20 lowercase alphabetic characters (format '^[a-z]{20}$')."
            )

        if supabase_direct_match:
            # Preserve raw netloc host case for strict project reference validation
            raw_netloc = parsed.netloc.rsplit("@", 1)[-1].strip()
            raw_host = raw_netloc.split(":")[0] if ":" in raw_netloc and not raw_netloc.endswith("]") else raw_netloc
            raw_match = SUPABASE_DIRECT_HOST_REGEX.match(raw_host)
            host_ref = raw_match.group(1) if raw_match else supabase_direct_match.group(1)
            if not SUPABASE_PROJECT_REF_REGEX.match(host_ref):
                raise ProductionDatabaseSafetyError(
                    f"Production safety violation: Supabase direct hostname project reference '{host_ref}' "
                    "is invalid. Expected exactly 20 lowercase alphabetic characters (format '^[a-z]{20}$')."
                )
            if host_ref != project_ref:
                raise ProductionDatabaseSafetyError(
                    f"Production safety violation: Supabase direct hostname project reference '{host_ref}' "
                    f"does not match configured SUPABASE_PROJECT_REF '{project_ref}'."
                )
            if parsed.port is not None and parsed.port != 5432:
                raise ProductionDatabaseSafetyError(
                    f"Production safety violation: Supabase direct connection requires port 5432 (got {parsed.port})."
                )
            username = (parsed.username or "").strip()
            if username != "postgres":
                raise ProductionDatabaseSafetyError(
                    f"Production safety violation: Supabase direct connection requires username 'postgres' (got '{username}')."
                )

        if supabase_pooler_match:
            if parsed.port is not None and parsed.port != 5432:
                raise ProductionDatabaseSafetyError(
                    f"Production safety violation: Supabase session pooler connection requires port 5432 (got {parsed.port}). "
                    "Transaction pooler (port 6543) is not permitted."
                )
            username = (parsed.username or "").strip()
            if not username.startswith("postgres."):
                raise ProductionDatabaseSafetyError(
                    f"Production safety violation: Supabase session pooler username '{username}' "
                    "must follow 'postgres.<project-ref>' format."
                )
            user_ref = username.split("postgres.", 1)[1]
            if not SUPABASE_PROJECT_REF_REGEX.match(user_ref):
                raise ProductionDatabaseSafetyError(
                    f"Production safety violation: Supabase session pooler project reference '{user_ref}' "
                    "in username is invalid. Expected exactly 20 lowercase alphabetic characters (format '^[a-z]{20}$')."
                )
            expected_username = f"postgres.{project_ref}"
            if username != expected_username:
                raise ProductionDatabaseSafetyError(
                    f"Production safety violation: Supabase session pooler username '{username}' "
                    f"does not match expected '{expected_username}'."
                )

    # 4 & 5. Reject development and test database names and patterns (SEC-02)
    RESERVED_DEV_SYSTEM_DB_NAMES = {
        "portfolio",
        "portfolio_dev",
        "portfolio-dev",
        "portfolio_test",
        "portfolio-test",
        "template0",
        "template1",
    }
    if db_name == "portfolio":
        raise ProductionDatabaseSafetyError(
            "Production safety violation: Target database name 'portfolio' is reserved for local development. "
            "Production operations must never target the development database."
        )
    if "test" in db_name:
        raise ProductionDatabaseSafetyError(
            f"Production safety violation: Target database name '{db_name}' contains 'test'. "
            "Production operations must never target test databases."
        )
    if db_name in RESERVED_DEV_SYSTEM_DB_NAMES or "dev" in db_name or db_name.endswith(("_dev", "-dev")):
        raise ProductionDatabaseSafetyError(
            f"Production safety violation: Target database name '{db_name}' is a reserved development or system database (contains development indicators). "
            "Production operations must target production databases (e.g. 'portfolio_prod')."
        )
    if db_name == "postgres":
        if not is_supabase:
            raise ProductionDatabaseSafetyError(
                "Production safety violation: Target database name 'postgres' is a reserved development or system database. "
                "It is only permitted for verified Supabase production endpoints."
            )

    # 8. SSL requirements for external hosts (Render external or Supabase)
    is_external = is_render_external or is_supabase
    if is_external:
        query_params = parse_qs(parsed.query)
        sslmode_values = [v.lower() for v in query_params.get("sslmode", [])]
        if not sslmode_values or not any(v in ("require", "verify-ca", "verify-full") for v in sslmode_values):
            raise ProductionDatabaseSafetyError(
                f"Production safety violation: External production host '{host}' requires sslmode=require. "
                "Append '?sslmode=require' to the connection URL."
            )


def validate_development_database_safety(url: Optional[str]) -> None:
    """
    Validator for local development migrations and operations.
    Ensures development mode only targets local development instances and never cloud or test databases.
    """
    if not url or not str(url).strip():
        raise DevelopmentDatabaseSafetyError(
            "Development safety violation: No database URL provided for development mode."
        )

    url_str = str(url).strip()
    try:
        parsed = urlsplit(url_str)
    except Exception as exc:
        raise DevelopmentDatabaseSafetyError(
            f"Development safety violation: Invalid database URL format: {type(exc).__name__}"
        ) from None

    host = (parsed.hostname or "").strip().lower()
    if not host:
        raise DevelopmentDatabaseSafetyError(
            "Development safety violation: Database URL is missing a valid hostname."
        )

    # Must be local loopback
    if host not in LOCAL_LOOPBACK_HOSTS and not host.startswith("127."):
        raise DevelopmentDatabaseSafetyError(
            f"Development safety violation: Target host '{host}' is not a local loopback address. "
            "Development migrations must only target localhost or 127.0.0.1."
        )

    db_name = (parsed.path or "").strip().lstrip("/").lower()
    if not db_name:
        raise DevelopmentDatabaseSafetyError(
            "Development safety violation: Database URL is missing a target database name."
        )

    if db_name == "portfolio_test" or "test" in db_name:
        raise DevelopmentDatabaseSafetyError(
            f"Development safety violation: Target database '{db_name}' is a test database. "
            "Use -x db_url for test database migrations."
        )


def resolve_migration_url(x_args: Optional[Dict[str, Any]] = None, process_env: Optional[Dict[str, str]] = None) -> str:
    """
    Resolves the migration URL based on explicit command-line arguments (-x db_url or -x env)
    and process environment variables with fail-closed safety checks.
    """
    x_args = x_args or {}
    env_dict = process_env if process_env is not None else os.environ

    db_url_arg = x_args.get("db_url")
    env_arg = x_args.get("env")

    # 1. Reject conflicting arguments
    if db_url_arg is not None and env_arg is not None:
        raise MigrationSafetyError(
            "Alembic migration execution rejected: Conflicting migration arguments. "
            "Do not specify both -x db_url and -x env simultaneously."
        )

    # 2. Test Mode (-x db_url=...)
    if db_url_arg is not None:
        url_str = str(db_url_arg).strip()
        if not url_str:
            raise MigrationSafetyError(
                "Alembic safety violation: -x db_url was provided but is empty. "
                "Explicit target must not be empty or fall back to development database."
            )
        from tests.safety import validate_test_database_safety
        from app.core.config import settings

        validate_test_database_safety(
            test_url=url_str,
            app_url=settings.DATABASE_URL,
            is_production=settings.is_production,
        )

        if url_str.startswith("postgresql://") and not url_str.startswith("postgresql+psycopg://"):
            url_str = url_str.replace("postgresql://", "postgresql+psycopg://", 1)
        return url_str

    # 3. Environment Modes (-x env=...)
    if env_arg is not None:
        mode = str(env_arg).strip().lower()
        if mode in ("production", "prod"):
            raw_url = env_dict.get("DATABASE_URL")
            validate_production_database_safety(raw_url, is_process_env=(process_env is None))

            url_str = str(raw_url).strip()
            if url_str.startswith("postgresql://") and not url_str.startswith("postgresql+psycopg://"):
                url_str = url_str.replace("postgresql://", "postgresql+psycopg://", 1)
            return url_str

        elif mode in ("development", "dev"):
            from app.core.config import settings
            raw_url = (
                env_dict.get("DATABASE_URL")
                or settings.DATABASE_URL
                or "postgresql://postgres:password@localhost:5432/portfolio"
            )
            validate_development_database_safety(raw_url)

            url_str = str(raw_url).strip()
            if url_str.startswith("postgresql://") and not url_str.startswith("postgresql+psycopg://"):
                url_str = url_str.replace("postgresql://", "postgresql+psycopg://", 1)
            return url_str

        else:
            raise MigrationSafetyError(
                f"Alembic migration execution rejected: Unknown migration mode '{env_arg}'. "
                "Allowed modes are 'development' (-x env=development) and 'production' (-x env=production)."
            )

    # 4. No mode specified -> Fail closed!
    raise MigrationSafetyError(
        "Alembic migration execution rejected: Explicit migration mode required. "
        "Specify -x env=development for local development, "
        "-x env=production for production, or "
        "-x db_url=<test_url> for test database migrations."
    )
