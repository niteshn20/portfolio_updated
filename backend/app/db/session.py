from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import Settings, settings


def normalize_database_url(url: str) -> str:
    """Normalizes postgres:// and postgresql:// schemes to postgresql+psycopg:// without altering query/host/credentials."""
    raw = url.strip()
    if raw.startswith("postgres://"):
        return "postgresql+psycopg://" + raw[len("postgres://"):]
    if raw.startswith("postgresql://"):
        return "postgresql+psycopg://" + raw[len("postgresql://"):]
    return raw


def get_engine_url(app_settings: Settings = settings) -> str:
    raw_url = (app_settings.DATABASE_URL or "").strip()
    if not raw_url:
        if app_settings.is_production:
            raise ValueError(
                "Production safety violation: DATABASE_URL is not configured in production."
            )
        raw_url = "postgresql://postgres:password@localhost:5432/portfolio"
    return normalize_database_url(raw_url)


engine = create_engine(
    get_engine_url(),
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    pool_recycle=300,
    connect_args={"connect_timeout": 5},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
