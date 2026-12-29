from __future__ import annotations

from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables.

    Secrets are never given development defaults. Production startup fails closed
    when the primary database URL is absent.
    """

    model_config = SettingsConfigDict(
        env_prefix="VIBE_",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Vibe Africa API"
    app_version: str = "0.1.0"
    environment: Literal["development", "test", "staging", "production"] = "development"
    database_url: SecretStr | None = Field(default=None, repr=False)

    @model_validator(mode="after")
    def require_database_in_production(self) -> "Settings":
        if self.environment == "production" and self.database_url is None:
            raise ValueError("VIBE_DATABASE_URL is required in production")
        return self

    def database_url_value(self) -> str | None:
        return self.database_url.get_secret_value() if self.database_url else None
