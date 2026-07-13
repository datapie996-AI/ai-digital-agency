from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    environment: Literal["development", "production", "testing"] = Field(
        default="development", alias="NEXUS_ENVIRONMENT"
    )
    log_level: str = Field(default="INFO", alias="NEXUS_LOG_LEVEL")
    browser_type: str = Field(default="chromium", alias="NEXUS_BROWSER_TYPE")
    headless: bool = Field(default=True, alias="NEXUS_HEADLESS")
    viewport_width: int = Field(default=1280, alias="NEXUS_VIEWPORT_WIDTH")
    viewport_height: int = Field(default=720, alias="NEXUS_VIEWPORT_HEIGHT")
    timeout: int = Field(default=30000, alias="NEXUS_TIMEOUT")
    download_directory: str = Field(default="./downloads", alias="NEXUS_DOWNLOAD_DIRECTORY")
    user_agent: str | None = Field(default=None, alias="NEXUS_USER_AGENT")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached settings instance."""
    return Settings()
