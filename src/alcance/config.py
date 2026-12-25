# import os
# from pathlib import Path
# from dotenv import load_dotenv

# load_dotenv()

# class Settings:
#     BASE_DIR = Path(__file__).resolve().parent.parent
#     BLACKBLAZE_APPLICATION_KEY = os.getenv("BLACKBLAZE_APPLICATION_KEY")
#     GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
#     GROQ_API_KEY = os.getenv("GROQ_API_KEY")
#     OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
#     QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
#     QDRANT_CLUSTER_ENDPOINT = os.getenv("QDRANT_CLUSTER_ENDPOINT")
#     DATABASE_URL = os.getenv("DATABASE_URL")
#     DATABASE_URL_POOLED = os.getenv("DATABASE_URL_POOLED")
#     UPSTASH_REDIS_REST_URL = os.getenv("UPSTASH_REDIS_REST_URL")
#     UPSTASH_REDIS_REST_TOKEN = os.getenv("UPSTASH_REDIS_REST_TOKEN")
#     LANGSMITH_TRACING = os.getenv("LANGSMITH_TRACING", "false").lower() == "true"
#     LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT")
#     LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
#     LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT")
#     BACKEND_URL = os.getenv("BACKEND_URL")
#     JINA_API_KEY = os.getenv("JINA_API_KEY")

#     RANDOM_SEED = 42
#     LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
#     LOG_FORMAT = os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")

#     DATA_DIR = BASE_DIR / "data"

#     get_settings = lambda: Settings()

"""Application settings, read from environment variables and an optional .env file."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Repo root: config.py -> alcance -> src -> repo root (three levels up from this file)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """All configuration in one validated object. Environment variables override defaults."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",  # used if present; CI has no .env and that is fine
        env_file_encoding="utf-8",
        extra="ignore",  # ignore unrelated variables in .env
        case_sensitive=False,  # GEMINI_API_KEY and gemini_api_key are the same
    )

    # --- general ---
    environment: Literal["dev", "ci", "prod"] = "dev"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: Literal["console", "json"] = "console"
    random_seed: int = 42
    data_dir: Path = PROJECT_ROOT / "data"

    # --- secrets: optional until a component needs them (CI has none of these) ---
    backblaze_application_key: SecretStr | None = None
    gemini_api_key: SecretStr | None = None
    groq_api_key: SecretStr | None = None
    openrouter_api_key: SecretStr | None = None
    jina_api_key: SecretStr | None = None
    qdrant_api_key: SecretStr | None = None
    database_url: SecretStr | None = None  # contains a password
    database_url_pooled: SecretStr | None = None
    upstash_redis_rest_token: SecretStr | None = None
    langsmith_api_key: SecretStr | None = None

    # --- non-secret endpoints and flags ---
    qdrant_cluster_endpoint: str | None = None
    upstash_redis_rest_url: str | None = None
    langsmith_tracing: bool = False  # "true" / "false" in .env
    langsmith_endpoint: str | None = None
    langsmith_project: str | None = None
    backend_url: str | None = None

    @field_validator("log_level", mode="before")
    @classmethod
    def _upper_log_level(cls, value: str) -> str:
        """Accept 'info' as well as 'INFO'."""
        return value.upper() if isinstance(value, str) else value

    def require(self, name: str) -> str:
        """Return a setting's value, or fail with a clear message if it is not set.

        Components call this at startup for the keys they need, e.g.
        settings.require("gemini_api_key").
        """
        value = getattr(self, name)
        if value is None:
            raise RuntimeError(f"Missing required setting {name.upper()}: add it to .env")
        return value.get_secret_value() if isinstance(value, SecretStr) else str(value)


@lru_cache
def get_settings() -> Settings:
    """Build the settings once and reuse them. Tests call get_settings.cache_clear()."""
    return Settings()
