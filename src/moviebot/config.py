from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    telegram_token: str = Field(alias="TELEGRAM_TOKEN")
    openrouter_api_key: str = Field(alias="OPENROUTER_API_KEY")
    openrouter_model: str = Field(alias="OPENROUTER_MODEL", default="openai/gpt-4o-mini")
    openrouter_base_url: str = Field(
        alias="OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1"
    )
    app_name: str = Field(alias="APP_NAME", default="moviebot")
    app_url: str = Field(alias="APP_URL", default="")


def get_settings() -> Settings:
    return Settings()
