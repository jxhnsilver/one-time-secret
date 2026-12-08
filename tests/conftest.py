import os

import pytest
from cryptography.fernet import Fernet
from httpx import AsyncClient, ASGITransport
from pydantic import SecretStr
from redis.asyncio import Redis
from testcontainers.community.redis import RedisContainer

from app.config import SecuritySettings
from app.main import app
from app.security import SecurityService

# Disable Ryuk sidecar container to prevent urllib3 closed-stream logging errors on pytest exit
os.environ["TESTCONTAINERS_RYUK_DISABLED"] = "true"

TEST_REDIS_PASSWORD = "test-redis-password"


@pytest.fixture(scope="session")
def redis_container():
    with RedisContainer(
            image="redis:8.8.4-alpine",
            password=TEST_REDIS_PASSWORD,
    ) as container:
        yield container


@pytest.fixture
async def redis_client(redis_container):
    client = Redis(
        host=redis_container.get_container_host_ip(),
        port=redis_container.get_exposed_port(6379),
        password=TEST_REDIS_PASSWORD,
        decode_responses=True,
    )

    yield client
    await client.flushall()
    await client.aclose()


@pytest.fixture
async def http_client(
        redis_client: Redis,
        security_service: SecurityService,
):
    app.state.redis = redis_client
    app.state.security = security_service

    async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
    ) as async_client:
        yield async_client


@pytest.fixture(scope="session")
def security_settings() -> SecuritySettings:
    return SecuritySettings(
        encryption_key=SecretStr(Fernet.generate_key().decode())
    )


@pytest.fixture(scope="session")
def security_service(security_settings: SecuritySettings) -> SecurityService:
    return SecurityService(settings=security_settings)
