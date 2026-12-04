from pydantic import BaseModel, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_TOKEN_BYTES = 32


class SecuritySettings(BaseModel):
    encryption_key: SecretStr
    token_bytes: int = DEFAULT_TOKEN_BYTES


class Settings(BaseSettings):
    security: SecuritySettings

    model_config = SettingsConfigDict(
        env_file=".env",
        env_nested_delimiter="__",
        extra="ignore",
    )

settings = Settings()  # type: ignore[call-arg]