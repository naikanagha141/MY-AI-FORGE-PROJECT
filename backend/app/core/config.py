"""Application configuration loaded cleanly from environment variables and .env."""

from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


def _load_dotenv_file() -> None:
    """Populate os.environ from project root .env if present without overriding real env vars."""
    candidates = [
        Path.cwd() / ".env",
        Path(__file__).resolve().parents[3] / ".env",
    ]
    for env_path in candidates:
        if not env_path.is_file():
            continue
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)
        break


def _parse_cors(raw: str | None) -> list[str]:
    if not raw:
        return ["http://localhost:3000"]
    raw = raw.strip()
    if raw.startswith("["):
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return [str(item) for item in parsed]
    return [item.strip() for item in raw.split(",") if item.strip()]


class Settings(BaseModel):
    """Typed runtime configuration for AI-FORGE backend services."""

    app_name: str = "AI-FORGE"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    app_debug: bool = True
    api_v1_prefix: str = "/api/v1"

    secret_key: str = Field(default="dev-only-insecure-secret-change-in-env", min_length=16)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    database_url: str = "postgresql+psycopg://aiforge:aiforge_dev_password@localhost:5432/aiforge"
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False

    redis_url: str = "redis://localhost:6379/0"

    s3_endpoint_url: str = "http://localhost:9000"
    s3_bucket_artifacts: str = "aiforge-artifacts"
    s3_bucket_models: str = "aiforge-models"

    openai_default_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://localhost:11434"
    ollama_default_model: str = "qwen2.5-coder:7b"

    @classmethod
    def from_env(cls) -> Settings:
        """Build Settings from environment variables after loading .env if present."""
        _load_dotenv_file()
        env_name = os.getenv("APP_ENV", "development").lower()
        if env_name not in {"development", "staging", "production", "test"}:
            env_name = "development"
        return cls(
            app_name=os.getenv("APP_NAME", "AI-FORGE"),
            app_env=env_name,  # type: ignore[arg-type]
            app_debug=os.getenv("APP_DEBUG", "true").lower() in {"1", "true", "yes"},
            api_v1_prefix=os.getenv("API_V1_PREFIX", "/api/v1"),
            secret_key=os.getenv("SECRET_KEY", "dev-only-insecure-secret-change-in-env"),
            jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
            access_token_expire_minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")),
            refresh_token_expire_days=int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")),
            cors_origins=_parse_cors(os.getenv("CORS_ORIGINS")),
            database_url=os.getenv(
                "DATABASE_URL",
                "postgresql+psycopg://aiforge:aiforge_dev_password@localhost:5432/aiforge",
            ),
            db_pool_size=int(os.getenv("DB_POOL_SIZE", "10")),
            db_max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "20")),
            db_echo=os.getenv("DB_ECHO", "false").lower() in {"1", "true", "yes"},
            redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
            s3_endpoint_url=os.getenv("S3_ENDPOINT_URL", "http://localhost:9000"),
            s3_bucket_artifacts=os.getenv("S3_BUCKET_ARTIFACTS", "aiforge-artifacts"),
            s3_bucket_models=os.getenv("S3_BUCKET_MODELS", "aiforge-models"),
            openai_default_model=os.getenv("OPENAI_DEFAULT_MODEL", "gpt-4o-mini"),
            ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            ollama_default_model=os.getenv("OLLAMA_DEFAULT_MODEL", "qwen2.5-coder:7b"),
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cached application settings singleton."""
    return Settings.from_env()
