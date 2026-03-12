from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "smart-ticket-system"
    app_env: str = "development"
    app_debug: bool = True
    api_prefix: str = "/api"
    secret_key: str = Field(default="change-me-in-production", min_length=16)
    access_token_expire_minutes: int = 60 * 24
    jwt_expire: int | None = None
    algorithm: str = "HS256"

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/smart_ticket"
    redis_url: str = "redis://localhost:6379/0"

    upload_dir: Path = BASE_DIR / "uploads"
    static_url_prefix: str = "/uploads"
    log_level: str = "INFO"

    scheduler_enabled: bool = True
    scheduler_timezone: str = "Asia/Shanghai"
    sla_scan_interval_minutes: int = 10

    cors_origins: list[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def token_expire_minutes(self) -> int:
        if self.jwt_expire is not None:
            return self.jwt_expire
        return self.access_token_expire_minutes


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    return settings
