from datetime import datetime, timezone, timedelta

from app.models import Secret
from app.schemas import SecretCreateRequest, SecretCreateResponse
from app.security import SecurityService

secret_storage: dict[str, Secret] = {}

class SecretService:
    def __init__(self, storage: dict[str, Secret], security: SecurityService):
        self.__storage = storage
        self.__security = security

    def create_secret(self, payload: SecretCreateRequest) -> SecretCreateResponse:
        secret_id = self.__security.generate_secret_id()
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=payload.ttl)

        secret = Secret(
            id=secret_id,
            encrypted_text=self.__security.encrypt(payload.text),
            expires_at=expires_at,
        )
        self.__storage[secret_id] = secret

        return SecretCreateResponse(
            id=secret_id,
            expires_at=expires_at,
        )
