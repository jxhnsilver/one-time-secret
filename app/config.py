from enum import StrEnum
from functools import lru_cache

from pydantic import BaseModel, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_TOKEN_BYTES = 32

class Environment(StrEnum):
    DEVELOPMENT = "development"
    PRODUCTION = "production"

class SecuritySettings(BaseModel):
    encryption_key: SecretStr
    token_bytes: int = DEFAULT_TOKEN_BYTES


class Settings(BaseSettings):
    environment: Environment = Environment.DEVELOPMENT
    security: SecuritySettings

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    @property
    def is_production(self) -> bool:
        return self.environment == Environment.PRODUCTION

@lru_cache
def get_settings():
    return Settings()  # type: ignore[call-arg]