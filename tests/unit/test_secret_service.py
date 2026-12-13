from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock

import pytest

from app.exceptions import InvalidDeleteTokenError, SecretNotFoundError, InvalidPassphraseError
from app.models import Secret
from app.schemas import (
    SecretCreateRequest,
    SecretCreateResponse,
    SecretRevealResponse,
    SecretMetadataResponse,
    SecretRevealRequest,
)
from app.security import SecurityService
from app.services import SecretService
from app.storage import RedisSecretStorage


@pytest.fixture
def mock_storage() -> AsyncMock:
    return AsyncMock(spec=RedisSecretStorage)


@pytest.fixture
def secret_service(
        mock_storage: AsyncMock,
        security_service: SecurityService,
) -> SecretService:
    return SecretService(mock_storage, security_service)


@pytest.fixture
def delete_token(security_service: SecurityService) -> str:
    return security_service.generate_token()


@pytest.fixture
def passphrase() -> str:
    return "test-secret-passphrase"


@pytest.fixture
def stored_secret(security_service: SecurityService, delete_token: str) -> Secret:
    return Secret(
        id="secret-123",
        encrypted_text=security_service.encrypt("top secret"),
        delete_token_hash=security_service.hash_token(delete_token),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
    )


@pytest.fixture
def protected_secret(
        security_service: SecurityService,
        delete_token: str,
        passphrase: str,
) -> Secret:
    return Secret(
        id="protected-secret-123",
        encrypted_text=security_service.encrypt("top secret"),
        passphrase_hash=security_service.hash_passphrase(passphrase),
        delete_token_hash=security_service.hash_token(delete_token),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
    )


class TestSecretService:
    async def test_create_secret_saves_encrypted_secret_and_returns_tokens(
            self,
            secret_service: SecretService,
            security_service: SecurityService,
            mock_storage: AsyncMock,
    ) -> None:
        payload = SecretCreateRequest(text="test data", ttl=3600)

        result = await secret_service.create_secret(payload=payload)

        saved_secret, saved_ttl = mock_storage.save.call_args.args

        assert isinstance(result, SecretCreateResponse)
        assert result.id == saved_secret.id
        assert result.expires_at == saved_secret.expires_at
        assert saved_secret.encrypted_text != payload.text
        assert saved_ttl == payload.ttl
        assert security_service.decrypt(saved_secret.encrypted_text) == payload.text
        assert security_service.verify_token(result.delete_token, saved_secret.delete_token_hash)
        mock_storage.save.assert_awaited_once()

    async def test_get_metadata_when_secret_exists_returns_metadata(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
            stored_secret: Secret,
    ) -> None:
        mock_storage.get.return_value = stored_secret

        result = await secret_service.get_metadata(stored_secret.id)

        assert isinstance(result, SecretMetadataResponse)
        assert result.id == stored_secret.id
        assert result.expires_at == stored_secret.expires_at
        mock_storage.get.assert_awaited_once_with(stored_secret.id)

    async def test_get_metadata_when_secret_not_exists_raises_secret_not_found_error(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
    ) -> None:
        mock_storage.get.return_value = None
        missing_secret_id = "missing-id"

        with pytest.raises(SecretNotFoundError) as exc_info:
            await secret_service.get_metadata(missing_secret_id)

        assert str(exc_info.value) == f"Secret with id '{missing_secret_id}' not found or expired"
        mock_storage.get.assert_awaited_once_with(missing_secret_id)

    async def test_reveal_secret_when_secret_exists_returns_decrypted_text(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
            stored_secret: Secret,
    ) -> None:
        mock_storage.get.return_value = stored_secret
        mock_storage.delete.return_value = True

        result = await secret_service.reveal_secret(stored_secret.id)

        assert isinstance(result, SecretRevealResponse)
        assert result.text == "top secret"
        mock_storage.get.assert_awaited_once_with(stored_secret.id)
        mock_storage.delete.assert_awaited_once_with(stored_secret.id)

    async def test_reveal_secret_when_not_found_raises_secret_not_found_error(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
    ) -> None:
        mock_storage.get.return_value = None
        missing_secret_id = "missing-id"

        with pytest.raises(SecretNotFoundError) as exc_info:
            await secret_service.reveal_secret(missing_secret_id)

        assert str(exc_info.value) == f"Secret with id '{missing_secret_id}' not found or expired"
        mock_storage.get.assert_awaited_once_with(missing_secret_id)
        mock_storage.delete.assert_not_awaited()

    async def test_reveal_secret_with_valid_passphrase_returns_decrypted_text(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
            protected_secret: Secret,
            passphrase: str,
    ) -> None:
        mock_storage.get.return_value = protected_secret
        mock_storage.delete.return_value = True

        result = await secret_service.reveal_secret(
            protected_secret.id,
            SecretRevealRequest(passphrase=passphrase),
        )

        assert isinstance(result, SecretRevealResponse)
        assert result.text == "top secret"
        mock_storage.get.assert_awaited_once_with(protected_secret.id)
        mock_storage.delete.assert_awaited_once_with(protected_secret.id)

    async def test_reveal_secret_when_passphrase_missing_raises_invalid_passphrase_error(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
            protected_secret: Secret,
    ) -> None:
        mock_storage.get.return_value = protected_secret

        with pytest.raises(InvalidPassphraseError):
            await secret_service.reveal_secret(protected_secret.id)

        mock_storage.get.assert_awaited_once_with(protected_secret.id)
        mock_storage.delete.assert_not_awaited()

    async def test_reveal_secret_when_passphrase_invalid_raises_invalid_passphrase_error(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
            protected_secret: Secret,
    ) -> None:
        mock_storage.get.return_value = protected_secret

        with pytest.raises(InvalidPassphraseError):
            await secret_service.reveal_secret(
                protected_secret.id,
                SecretRevealRequest(passphrase="wrong-passphrase"),
            )

        mock_storage.get.assert_awaited_once_with(protected_secret.id)
        mock_storage.delete.assert_not_awaited()

    async def test_reveal_secret_when_already_deleted_during_reveal_raises_not_found(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
            stored_secret: Secret,
    ) -> None:
        mock_storage.get.return_value = stored_secret
        mock_storage.delete.return_value = False

        with pytest.raises(SecretNotFoundError) as exc_info:
            await secret_service.reveal_secret(stored_secret.id)

        assert str(exc_info.value) == f"Secret with id '{stored_secret.id}' not found or expired"
        mock_storage.get.assert_awaited_once_with(stored_secret.id)
        mock_storage.delete.assert_awaited_once_with(stored_secret.id)

    async def test_delete_secret_with_valid_token_deletes_secret(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
            stored_secret: Secret,
            delete_token: str,
    ) -> None:
        mock_storage.get.return_value = stored_secret
        mock_storage.delete.return_value = True

        await secret_service.delete_secret(stored_secret.id, delete_token)

        mock_storage.get.assert_awaited_once_with(stored_secret.id)
        mock_storage.delete.assert_awaited_once_with(stored_secret.id)

    @pytest.mark.parametrize("wrong_delete_token", ["wrong-token", ""])
    async def test_delete_secret_with_invalid_token_raises_invalid_delete_token_error(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
            stored_secret: Secret,
            wrong_delete_token: str,
    ) -> None:
        mock_storage.get.return_value = stored_secret

        with pytest.raises(InvalidDeleteTokenError) as exc_info:
            await secret_service.delete_secret(stored_secret.id, wrong_delete_token)

        assert str(exc_info.value) == "Invalid delete token"
        mock_storage.get.assert_awaited_once_with(stored_secret.id)
        mock_storage.delete.assert_not_awaited()

    async def test_delete_secret_when_not_found_raises_secret_not_found_error(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
    ) -> None:
        mock_storage.get.return_value = None
        missing_secret_id = "missing-id"

        with pytest.raises(SecretNotFoundError) as exc_info:
            await secret_service.delete_secret(missing_secret_id, "any-token")

        assert str(exc_info.value) == f"Secret with id '{missing_secret_id}' not found or expired"
        mock_storage.get.assert_awaited_once_with(missing_secret_id)
        mock_storage.delete.assert_not_awaited()

    async def test_delete_secret_when_deleted_concurrently_raises_secret_not_found_error(
            self,
            secret_service: SecretService,
            mock_storage: AsyncMock,
            stored_secret: Secret,
            delete_token: str,
    ) -> None:
        mock_storage.get.return_value = stored_secret
        mock_storage.delete.return_value = False

        with pytest.raises(SecretNotFoundError) as exc_info:
            await secret_service.delete_secret(stored_secret.id, delete_token)

        assert str(exc_info.value) == f"Secret with id '{stored_secret.id}' not found or expired"
        mock_storage.get.assert_awaited_once_with(stored_secret.id)
        mock_storage.delete.assert_awaited_once_with(stored_secret.id)
