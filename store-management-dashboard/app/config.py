"""Configuration - supports SQLite (dev) and AWS RDS/PostgreSQL (prod)."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "Store Management Dashboard"
    debug: bool = True

    # Database - SQLite for dev, set DATABASE_URL for PostgreSQL/RDS
    database_url: str = "sqlite+aiosqlite:///./store.db"

    # AWS (optional - set in env for production)
    aws_region: str = "us-east-1"
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None
    s3_bucket: str | None = None
    cloudwatch_log_group: str | None = None

    # SOC / Security
    audit_log_to_cloudwatch: bool = False
    enable_soc_alerts: bool = True

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
