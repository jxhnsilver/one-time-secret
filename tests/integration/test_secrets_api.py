import pytest
from httpx import AsyncClient
from fastapi import status
from redis.asyncio import Redis


@pytest.fixture
async def created_secret(http_client: AsyncClient) -> dict[str, str]:
    response = await http_client.post(
        "/secrets",
        json={"text": "top secret data", "ttl": 300},
    )
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()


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
