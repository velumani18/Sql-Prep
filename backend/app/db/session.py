import os
import logging
from datetime import datetime, timezone, date, timedelta
from typing import Generator
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import OperationalError

from .models import Base

from app.config import settings

logger = logging.getLogger("sqlforge.db")

engine = None
SessionLocal = None
ACTIVE_DB_TYPE = "unknown"


def _create_database_engine():
    global engine, SessionLocal, ACTIVE_DB_TYPE

    target_url = settings.DATABASE_URL
    if target_url.startswith("postgresql://"):
        target_url = target_url.replace("postgresql://", "postgresql+psycopg2://", 1)

    if target_url.startswith("postgresql"):
        try:
            safe_target = target_url.split("@")[-1] if "@" in target_url else target_url
            logger.info("Attempting connection to PostgreSQL at %s", safe_target)
            test_engine = create_engine(
                target_url,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20,
            )
            with test_engine.connect():
                pass
            engine = test_engine
            ACTIVE_DB_TYPE = "postgresql"
            logger.info("Successfully connected to PostgreSQL database!")
        except Exception as e:
            logger.warning(
                "Could not connect to PostgreSQL (%s). Falling back to SQLite at '%s'.",
                str(e),
                settings.SQLITE_FALLBACK_URL,
            )
            engine = create_engine(
                settings.SQLITE_FALLBACK_URL,
                connect_args={"check_same_thread": False},
            )
            ACTIVE_DB_TYPE = "sqlite"
    else:
        engine = create_engine(
            target_url,
            connect_args={"check_same_thread": False} if "sqlite" in target_url else {},
        )
        ACTIVE_DB_TYPE = "sqlite" if "sqlite" in target_url else "other"

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return engine


_create_database_engine()


def get_db() -> Generator[Session, None, None]:
    """FastAPI Dependency for database session management."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Creates tables in the active database if they do not exist."""
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully (%s).", ACTIVE_DB_TYPE)


# Auto-initialize on module import
init_db()
