import json
from pathlib import Path
from typing import List, Optional, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE_PATH = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    ADMIN_USERNAME: str = Field(default="nitesh")
    ADMIN_PASSWORD: str = Field(default="password_with_username")
    SESSION_SECRET: str = Field(
        default="c8e7b4194f4a3c18b7625de02d8471c6e1a9035fd792e3458bfa792415d86214",
        min_length=32,
    )
    ENVIRONMENT: str = Field(default="development")
    PORT: int = Field(default=8000)
    CORS_ORIGINS: Union[List[str], str] = Field(
        default=["http://localhost:5173", "http://127.0.0.1:5173"]
    )
    DATABASE_URL: Optional[str] = Field(default=None)
    TEST_DATABASE_URL: Optional[str] = Field(default=None)
    CLOUDFLARE_DEPLOY_HOOK_URL: Optional[str] = Field(default=None)

    # Cloudflare R2 Storage Configuration (Retained for backward compatibility)
    R2_ACCOUNT_ID: Optional[str] = Field(default=None)
    R2_ACCESS_KEY_ID: Optional[str] = Field(default=None)
    R2_SECRET_ACCESS_KEY: Optional[str] = Field(default=None)
    R2_BUCKET_NAME: Optional[str] = Field(default=None)
    R2_PUBLIC_URL: Optional[str] = Field(default=None)

    # Generalized S3 / Supabase Storage Configuration
    STORAGE_PROVIDER: str = Field(default="supabase")
    STORAGE_ENDPOINT_URL: Optional[str] = Field(default=None)
    STORAGE_REGION: Optional[str] = Field(default=None)
    STORAGE_ACCESS_KEY_ID: Optional[str] = Field(default=None)
    STORAGE_SECRET_ACCESS_KEY: Optional[str] = Field(default=None)
    STORAGE_BUCKET_NAME: Optional[str] = Field(default=None)
    STORAGE_PUBLIC_URL: Optional[str] = Field(default=None)

    # Supabase Project Identity Reference
    SUPABASE_PROJECT_REF: Optional[str] = Field(default=None)

    # Trusted Proxy & IP Extraction Configuration
    TRUST_PROXY_HEADERS: bool = Field(default=False)
    TRUSTED_PROXIES: Union[List[str], str] = Field(
        default=["127.0.0.1", "::1"]
    )

    COOKIE_NAME: str = "admin_session"
    CSRF_COOKIE_NAME: str = "csrf_token"
    SESSION_DURATION_SECONDS: int = 8 * 60 * 60  # 8 hours
    PREAUTH_CSRF_DURATION_SECONDS: int = 15 * 60  # 15 minutes

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE_PATH),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("CORS_ORIGINS", "TRUSTED_PROXIES", mode="before")
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            v_trimmed = v.strip()
            if v_trimmed.startswith("[") and v_trimmed.endswith("]"):
                try:
                    return json.loads(v_trimmed)
                except Exception:
                    pass
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    @field_validator("SESSION_SECRET")
    @classmethod
    def validate_session_secret(cls, v: str) -> str:
        trimmed = v.strip()
        if len(trimmed) < 32:
            raise ValueError("SESSION_SECRET must be at least 32 characters long.")
        return trimmed

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"

    def validate_production_storage(self) -> None:
        """Enforces that production has all required storage credentials."""
        if not self.is_production:
            return

        provider = (self.STORAGE_PROVIDER or "supabase").strip().lower()
        if provider == "supabase":
            missing = []
            if not self.STORAGE_ENDPOINT_URL:
                missing.append("STORAGE_ENDPOINT_URL")
            if not (self.STORAGE_ACCESS_KEY_ID or self.R2_ACCESS_KEY_ID):
                missing.append("STORAGE_ACCESS_KEY_ID")
            if not (self.STORAGE_SECRET_ACCESS_KEY or self.R2_SECRET_ACCESS_KEY):
                missing.append("STORAGE_SECRET_ACCESS_KEY")
            if not (self.STORAGE_BUCKET_NAME or self.R2_BUCKET_NAME):
                missing.append("STORAGE_BUCKET_NAME")
            if missing:
                raise ValueError(
                    f"Production startup failed: Supabase Storage configuration missing: {', '.join(missing)}"
                )
        elif provider == "r2":
            missing = [
                k
                for k in ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET_NAME")
                if not getattr(self, k)
            ]
            if missing:
                raise ValueError(
                    f"Production startup failed: Cloudflare R2 credentials missing: {', '.join(missing)}"
                )
        else:
            raise ValueError(f"Production startup failed: Unsupported STORAGE_PROVIDER '{self.STORAGE_PROVIDER}'.")

    @property
    def cookie_secure(self) -> bool:
        return self.is_production

    @property
    def cookie_samesite(self) -> str:
        # Cross-site in production requires 'none' and 'secure=True'
        # Local development with Vite proxy works seamlessly with 'lax'
        return "none" if self.is_production else "lax"


settings = Settings()
