from datetime import datetime

import pytest
from httpx import AsyncClient
from fastapi import status
from redis.asyncio import Redis

from app.schemas import MIN_TTL_SECONDS, MAX_SECRET_LENGTH, MAX_TTL_SECONDS


@pytest.fixture
async def created_secret(http_client: AsyncClient) -> dict[str, str]:
    response = await http_client.post(
        "/secrets",
        json={"text": "top secret data", "ttl": 300},
    )
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()


class TestCreateSecretApi:
    async def test_create_secret_with_valid_payload_returns_201_and_saves_to_redis(
            self,
            http_client: AsyncClient,
            redis_client: Redis,
    ) -> None:
        response = await http_client.post(
            "/secrets",
            json={"text": "top secret data", "ttl": 300},
        )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert set(data.keys()) == {"id", "expires_at", "delete_token"}
        assert data["id"]
        assert data["delete_token"]
        assert datetime.fromisoformat(data["expires_at"])
        assert await redis_client.exists(f"secret:{data["id"]}") == 1

    @pytest.mark.parametrize(
        "invalid_payload",
        [
            {},
            {"text": ""},
            {"text": 123},
            {"text": None},
            {"ttl": MIN_TTL_SECONDS},
            {"text": "x" * (MAX_SECRET_LENGTH + 1)},
            {"text": "secret", "ttl": None},
            {"text": "secret", "ttl": "not-an-int"},
            {"text": "secret", "ttl": MIN_TTL_SECONDS - 1},
            {"text": "secret", "ttl": MAX_TTL_SECONDS + 1},
        ]
    )
    async def test_create_secret_with_invalid_payload_returns_422(
            self,
            http_client: AsyncClient,
            redis_client: Redis,
            invalid_payload: dict[str, str],
    ) -> None:
        response = await http_client.post(
            "/secrets",
            json=invalid_payload,
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
        assert await redis_client.dbsize() == 0


class TestGetSecretMetadataApi:
    async def test_get_metadata_when_secret_exists_returns_200_and_keeps_secret(
            self,
            http_client: AsyncClient,
            redis_client: Redis,
            created_secret: dict[str, str],
    ) -> None:
        secret_id = created_secret["id"]
        response = await http_client.get(
            f"/secrets/{secret_id}",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {
            "id": secret_id,
            "expires_at": created_secret["expires_at"],
        }
        assert await redis_client.exists(f"secret:{secret_id}") == 1

    async def test_get_metadata_when_secret_not_found_returns_404(
            self,
            http_client: AsyncClient,
            redis_client: Redis,
    ) -> None:
        response = await http_client.get(
            "/secrets/non-existent-id"
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestRevealSecretApi:
    async def test_reveal_secret_when_secret_exists_returns_200_and_deletes_secret(
            self,
            http_client: AsyncClient,
            redis_client: Redis,
            created_secret: dict[str, str],
    ) -> None:
        secret_id = created_secret["id"]
        response = await http_client.post(
            f"/secrets/{secret_id}/reveal"
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"text": "top secret data"}
        assert await redis_client.exists(f"secret:{secret_id}") == 0

    async def test_reveal_secret_second_time_returns_404(
            self,
            http_client: AsyncClient,
            created_secret: dict[str, str],
    ) -> None:
        secret_id = created_secret["id"]

        first_response = await http_client.post(
            f"/secrets/{secret_id}/reveal"
        )
        second_response = await http_client.post(
            f"/secrets/{secret_id}/reveal"
        )

        assert first_response.status_code == status.HTTP_200_OK
        assert second_response.status_code == status.HTTP_404_NOT_FOUND

    async def test_reveal_nonexistent_secret_returns_404(
            self,
            http_client: AsyncClient,
    ) -> None:
        response = await http_client.post("/secrets/non-existent-id/reveal")

        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestDeleteSecretApi:
    async def test_delete_secret_with_valid_token_returns_204_and_removes_secret(
            self,
            http_client: AsyncClient,
            redis_client: Redis,
            created_secret: dict[str, str],
    ) -> None:
        secret_id = created_secret["id"]
        delete_token = created_secret["delete_token"]

        response = await http_client.delete(
            f"/secrets/{secret_id}",
            headers={"X-Delete-Token": delete_token},
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert await redis_client.exists(f"secret:{secret_id}") == 0

    async def test_delete_secret_with_invalid_token_returns_403_and_keeps_secret(
            self,
            http_client: AsyncClient,
            redis_client: Redis,
            created_secret: dict[str, str],
    ) -> None:
        secret_id = created_secret["id"]

        response = await http_client.delete(
            f"/secrets/{secret_id}",
            headers={"X-Delete-Token": "wrong-delete-token"},
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert await redis_client.exists(f"secret:{secret_id}") == 1

    @pytest.mark.parametrize(
        "headers",
        [
            {},
            {"X-Delete-Token": ""},
            {"X-Delete-Token": "x" * 129},
        ],
    )
    async def test_delete_secret_with_invalid_header_returns_422(
            self,
            http_client: AsyncClient,
            headers: dict[str, str],
    ) -> None:
        response = await http_client.delete(
            "/secrets/any-secret-id",
            headers=headers,
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    async def test_delete_nonexistent_secret_returns_404(
            self,
            http_client: AsyncClient,
    ) -> None:
        response = await http_client.delete(
            "/secrets/non-existent-id",
            headers={"X-Delete-Token": "any-token"},
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
