"""
Application configuration using Pydantic Settings.

All configuration is loaded from environment variables.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = False

    # LINE Messaging API
    line_channel_id: str = Field(default="")
    line_channel_secret: str = Field(default="")
    line_channel_access_token: str = Field(default="")

    # Database (optional - leave empty to run without database)
    database_url: str = Field(default="")

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == "production"

    @property
    def line_configured(self) -> bool:
        """Check if LINE credentials are configured."""
        return bool(
            self.line_channel_id
            and self.line_channel_secret
            and self.line_channel_access_token
        )

    @property
    def database_enabled(self) -> bool:
        """Check if database is configured."""
        return bool(self.database_url)


@lru_cache
def get_settings() -> Settings:
    """
    Get cached settings instance.

    Uses lru_cache to ensure settings are only loaded once.
    """
    return Settings()


# Convenience export
settings = get_settings()
