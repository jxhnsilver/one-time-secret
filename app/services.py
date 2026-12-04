from datetime import datetime, timezone, timedelta

from app.exceptions import SecretNotFoundError
from app.models import Secret
from app.schemas import SecretCreateRequest, SecretCreateResponse, SecretMetaDataResponse, SecretRevealResponse
from app.security import SecurityService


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
        )

    def get_metadata(self, secret_id: str) -> SecretMetaDataResponse:
        secret = self.__storage.get(secret_id)
        if secret is None:
            raise SecretNotFoundError(secret_id)

        return SecretMetaDataResponse(
            id=secret.id,
            expires_at=secret.expires_at,
        )

    def reveal_secret(self, secret_id: str) -> SecretRevealResponse:
        secret = self.__storage.get(secret_id)
        if secret is None:
            raise SecretNotFoundError(secret_id)

        return SecretRevealResponse(
            text=self.__security.decrypt(secret.encrypted_text),
        )

    def delete_secret(self, secret_id: str) -> None:
        secret = self.__storage.pop(secret_id, None)
        if secret is None:
            raise SecretNotFoundError(secret_id)
