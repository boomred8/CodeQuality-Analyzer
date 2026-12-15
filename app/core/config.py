from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration."""
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="CQA_",
        extra="ignore",
    )

    app_name: str = "CodeQuality Analyzer"
    app_version: str = "0.1.0"

    environment: Literal["development", "production"] = "development"
    debug: bool = False

    allowed_hosts: list[str] = Field(
        default_factory=lambda: [
            "localhost",
            "127.0.0.1",
        ]
    )

    max_file_size: int = Field(
        default=1024 * 1024,
        gt=0,
        le=5 * 1024 * 1024,
    )

    max_code_length: int = Field(
        default=100_000,
        gt=0,
        le=1_000_000,
    )

    analyzer_timeout: int = Field(
        default=30,
        ge=1,
        le=120,
    )

    max_concurrent_scans: int = Field(
        default=2,
        ge=1,
        le=10,
    )

    max_request_size: int = Field(
        default=2 * 1024 * 1024,
        ge=1024,
        le=10 * 1024 * 1024,
    )

    rate_limit_requests: int = Field(
        default=10,
        ge=1,
        le=100,
    )

    rate_limit_window: int = Field(
        default=60,
        ge=1,
        le=3600,
    )

    allowed_origins: list[str] = Field(
        default_factory=lambda: [
            "http://127.0.0.1:8000",
            "http://localhost:8000",
        ]
    )

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
