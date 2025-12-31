from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import get_settings

settings = get_settings()

# Build engine kwargs based on database type
engine_kwargs = {
    "echo": settings.debug,
}

# pool_pre_ping is not supported by SQLite
if not settings.database_url.startswith("sqlite"):
    engine_kwargs["pool_pre_ping"] = True

# For SQLite, we need connect_args to allow multi-threading
if settings.database_url.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(settings.database_url, **engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency for getting database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
