from pathlib import Path

from pydantic import PositiveInt, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        hide_input_in_errors=True,
    )

    app_env: str = "development"
    database_url: str = "sqlite+aiosqlite:///./vaani.db"
    sarvam_api_key: SecretStr = SecretStr("")
    token_secret: SecretStr = SecretStr("")
    token_ttl_seconds: PositiveInt = 7200
