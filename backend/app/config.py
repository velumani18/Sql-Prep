import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parents[2]  # backend/
load_dotenv(BASE_DIR / ".env")


class Settings(BaseModel):
    APP_NAME: str = os.getenv("APP_NAME", "SQLForge Engine API")
    VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DEFAULT_TIMEOUT_SECONDS: float = float(os.getenv("DEFAULT_TIMEOUT_SECONDS", "2.0"))
    MAX_OUTPUT_ROWS: int = int(os.getenv("MAX_OUTPUT_ROWS", "1000"))
    MAX_QUERY_LENGTH_CHARS: int = int(os.getenv("MAX_QUERY_LENGTH_CHARS", "10000"))
    PROGRESS_HANDLER_OPCODES: int = int(os.getenv("PROGRESS_HANDLER_OPCODES", "5000"))

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://sqlforge:sqlforge@localhost:5432/sqlforge",
    )
    SQLITE_FALLBACK_URL: str = os.getenv("SQLITE_FALLBACK_URL", "sqlite:///./sqlforge_progress.db")

    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "change-me-in-dev")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))  # 7 days

    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")


settings = Settings()
