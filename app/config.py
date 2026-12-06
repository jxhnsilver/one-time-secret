from enum import StrEnum
from functools import lru_cache

from pydantic import BaseModel, SecretStr, RedisDsn, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_TOKEN_BYTES = 32

DEFAULT_REDIS_HOST = "localhost"
DEFAULT_REDIS_PORT = 6379
DEFAULT_REDIS_DB = 0


class Environment(StrEnum):
    DEVELOPMENT = "development"
    PRODUCTION = "production"


class SecuritySettings(BaseModel):
    encryption_key: SecretStr
    token_bytes: int = DEFAULT_TOKEN_BYTES


class RedisSettings(BaseModel):
    host: str = DEFAULT_REDIS_HOST
    port: int = DEFAULT_REDIS_PORT
    db: int = DEFAULT_REDIS_DB
    password: SecretStr | None = None

    @property
    def url(self) -> str:
        return str(
            RedisDsn.build(
                scheme="redis",
                password=self.password.get_secret_value() if self.password else None,
                host=self.host,
                port=self.port,
                path=str(self.db),
            )
        )


class Settings(BaseSettings):
    environment: Environment = Environment.DEVELOPMENT
    security: SecuritySettings
    redis: RedisSettings = Field(default_factory=RedisSettings)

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
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
