from __future__ import annotations

from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables.

    Secrets are never given development defaults. Production startup fails closed
    when the primary database URL is absent. Firebase authentication is disabled
    unless an owner explicitly configures its project and managed credentials.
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
    firebase_auth_enabled: bool = False
    firebase_project_id: str | None = Field(default=None, min_length=1)
    firebase_check_revoked: bool = True

    @model_validator(mode="after")
    def validate_runtime_configuration(self) -> "Settings":
        if self.environment == "production" and self.database_url is None:
            raise ValueError("VIBE_DATABASE_URL is required in production")
        if self.firebase_auth_enabled and not self.firebase_project_id:
            raise ValueError(
                "VIBE_FIREBASE_PROJECT_ID is required when Firebase authentication is enabled"
            )
        return self

    def database_url_value(self) -> str | None:
        return self.database_url.get_secret_value() if self.database_url else None
