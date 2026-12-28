import os
import urllib.parse
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from app.core.config import settings
from app.core.logging import logger
from app.database.base import Base


def _normalize_db_url(raw_url: str) -> str:
    """
    Ensure PostgreSQL URLs use psycopg2 driver and proper URL encoding.
    """
    if not raw_url:
        return "sqlite:///./reaper.db"

    if raw_url.startswith("postgresql://") or raw_url.startswith("postgres://"):
        scheme_prefix = "postgresql+psycopg2://"
        rest = raw_url.split("://", 1)[1]

        # Handle unencoded @ characters in password
        if "@" in rest and rest.count("@") > 1:
            userpass, hostdb = rest.rsplit("@", 1)
            if ":" in userpass:
                user, password = userpass.split(":", 1)
                encoded_pw = urllib.parse.quote_plus(password)
                return f"{scheme_prefix}{user}:{encoded_pw}@{hostdb}"
        elif raw_url.startswith("postgresql://"):
            return raw_url.replace("postgresql://", scheme_prefix, 1)
        elif raw_url.startswith("postgres://"):
            return raw_url.replace("postgres://", scheme_prefix, 1)

    return raw_url


def _create_database_engine():
    configured_url = settings.DATABASE_URL
    normalized_url = _normalize_db_url(configured_url)

    if normalized_url.startswith("sqlite"):
        logger.info(f"Database configured explicitly for SQLite local storage: {normalized_url}")
        return create_engine(normalized_url, connect_args={"check_same_thread": False})

    # PostgreSQL / Supabase
    try:
        engine = create_engine(
            normalized_url,
            pool_pre_ping=True,
            pool_size=10,
            max_overflow=20,
            connect_args={"connect_timeout": 5}
        )
        # Probe connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Successfully connected to primary persistent PostgreSQL / Supabase database.")
        return engine
    except Exception as e:
        error_msg = f"Failed to connect to persistent database ({type(e).__name__})"
        logger.error(error_msg)

        if settings.USE_SQLITE_FALLBACK:
            fallback_url = "sqlite:///./reaper.db"
            logger.warning(
                f"USE_SQLITE_FALLBACK is enabled. Falling back to local development SQLite database: {fallback_url}"
            )
            return create_engine(fallback_url, connect_args={"check_same_thread": False})

        raise RuntimeError(
            f"{error_msg}. To allow local standalone execution without a reachable PostgreSQL cluster, "
            f"set USE_SQLITE_FALLBACK=true in your environment or set DATABASE_URL=sqlite:///./reaper.db."
        ) from e


engine = _create_database_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency yielding a database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables without creating a shared demo account."""
    try:
        import app.models  # noqa: F401
        Base.metadata.create_all(bind=engine)
        # Convert legacy persisted bearer tokens to one-way digests without
        # dropping accounts or invalidating otherwise-valid existing sessions.
        from app.models.user import Session as StoredSession
        from app.repositories.user_repo import refresh_token_digest
        with SessionLocal.begin() as db:
            for row in db.query(StoredSession).filter(~StoredSession.refresh_token.startswith("sha256:")).all():
                row.refresh_token = refresh_token_digest(row.refresh_token)
        logger.info("Database schemas initialized successfully.")

        # Do not create shared demo accounts with known credentials. Existing
        # user records are preserved; new accounts must register normally.
    except Exception as e:
        logger.error(f"Error during init_db: {e}")
        raise
