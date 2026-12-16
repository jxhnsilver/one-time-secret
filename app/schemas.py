from datetime import datetime

from pydantic import BaseModel, Field

MIN_SECRET_LENGTH = 1
MAX_SECRET_LENGTH = 10_000

MIN_PASSPHRASE_LENGTH = 8
MAX_PASSPHRASE_LENGTH = 64
PASSPHRASE_PATTERN = r"^[\x20-\x7E]+$"

MIN_TTL_SECONDS = 60  # 1 minute
MAX_TTL_SECONDS = 86_400  # 24 hours
DEFAULT_TTL_SECONDS = 3_600  # 1 hour


class SecretCreateRequest(BaseModel):
    text: str = Field(
        min_length=MIN_SECRET_LENGTH,
        max_length=MAX_SECRET_LENGTH,
    )
    passphrase: str | None = Field(
        default=None,
        min_length=MIN_PASSPHRASE_LENGTH,
        max_length=MAX_PASSPHRASE_LENGTH,
        pattern=PASSPHRASE_PATTERN,
    )
    ttl: int = Field(
        default=DEFAULT_TTL_SECONDS,
        ge=MIN_TTL_SECONDS,
        le=MAX_TTL_SECONDS,
    )


class SecretCreateResponse(BaseModel):
    id: str
    expires_at: datetime
    delete_token: str


class SecretMetadataResponse(BaseModel):
    id: str
    has_passphrase: bool
    expires_at: datetime


class SecretRevealRequest(BaseModel):
    passphrase: str = Field(
        min_length=MIN_PASSPHRASE_LENGTH,
        max_length=MAX_PASSPHRASE_LENGTH,
    )


class SecretRevealResponse(BaseModel):
    text: str
