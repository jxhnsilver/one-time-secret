from datetime import datetime

from pydantic import BaseModel, Field

MIN_SECRET_LENGTH = 1
MAX_SECRET_LENGTH = 10_000

MIN_TTL_SECONDS = 60  # 1 minute
MAX_TTL_SECONDS = 86_400  # 24 hours
DEFAULT_TTL_SECONDS = 3_600  # 1 hour


class SecretCreateRequest(BaseModel):
    text: str = Field(
        min_length=MIN_SECRET_LENGTH,
        max_length=MAX_SECRET_LENGTH,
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


class SecretMetaDataResponse(BaseModel):
    id: str
    expires_at: datetime


class SecretRevealResponse(BaseModel):
    text: str
