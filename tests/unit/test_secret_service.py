from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock

import pytest

from app.exceptions import InvalidDeleteTokenError, SecretNotFoundError
from app.models import Secret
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
def stored_secret(security_service: SecurityService, delete_token: str) -> Secret:
    return Secret(
        id="secret-123",
        encrypted_text=security_service.encrypt("top secret"),
        delete_token_hash=security_service.hash_token(delete_token),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
    )


class TestSecretService:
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
        mock_storage.get.assert_awaited_once_with("missing-id")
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
