from datetime import datetime, timedelta, timezone

from app.exceptions import SecretNotFoundError, InvalidDeleteTokenError, InvalidPassphraseError
from app.models import Secret
from app.schemas import (
    SecretCreateRequest,
    SecretCreateResponse,
    SecretMetadataResponse,
    SecretRevealResponse, SecretRevealRequest,
)
from app.security import SecurityService
from app.storage import RedisSecretStorage


class SecretService:
    def __init__(self, storage: RedisSecretStorage, security: SecurityService) -> None:
        self._storage = storage
        self._security = security

    async def create_secret(self, payload: SecretCreateRequest) -> SecretCreateResponse:
        secret_id = self._security.generate_token()
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=payload.ttl)
        delete_token = self._security.generate_token()

        secret = Secret(
            id=secret_id,
            encrypted_text=self._security.encrypt(payload.text),
            passphrase_hash=(
                self._security.hash_passphrase(payload.passphrase) if payload.passphrase is not None else None
            ),
            delete_token_hash=self._security.hash_token(delete_token),
            expires_at=expires_at,
        )
        await self._storage.save(secret, payload.ttl)

        return SecretCreateResponse(id=secret_id, expires_at=expires_at, delete_token=delete_token)

    async def get_metadata(self, secret_id: str) -> SecretMetadataResponse:
        secret = await self._storage.get(secret_id)
        if secret is None:
            raise SecretNotFoundError(secret_id)

        return SecretMetadataResponse(
            id=secret.id,
            expires_at=secret.expires_at,
            has_passphrase=secret.passphrase_hash is not None,
        )

    async def reveal_secret(self, secret_id: str, payload: SecretRevealRequest | None = None) -> SecretRevealResponse:
        secret = await self._storage.get(secret_id)
        if secret is None:
            raise SecretNotFoundError(secret_id)

        if secret.passphrase_hash is not None:
            if payload is None:
                raise InvalidPassphraseError()

            is_valid_passphrase = self._security.verify_passphrase(
                passphrase=payload.passphrase,
                hashed_passphrase=secret.passphrase_hash,
            )

            if not is_valid_passphrase:
                raise InvalidPassphraseError()

        is_deleted = await self._storage.delete(secret_id)
        if not is_deleted:
            raise SecretNotFoundError(secret_id)

        return SecretRevealResponse(
            text=self._security.decrypt(secret.encrypted_text),
        )

    async def delete_secret(self, secret_id: str, delete_token: str) -> None:
        secret = await self._storage.get(secret_id)
        if secret is None:
            raise SecretNotFoundError(secret_id)

        is_valid_delete_token = self._security.verify_token(
            token=delete_token,
            token_hash=secret.delete_token_hash
        )

        if not is_valid_delete_token:
            raise InvalidDeleteTokenError()

        is_deleted = await self._storage.delete(secret_id)
        if not is_deleted:
            raise SecretNotFoundError(secret_id)
