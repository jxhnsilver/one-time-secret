from typing import Annotated

from fastapi import Depends, Request
from redis.asyncio import Redis

from app.config import get_settings
from app.security import SecurityService
from app.services import SecretService
from app.storage import RedisSecretStorage


def create_redis() -> Redis:
    redis_settings = get_settings().redis
    return Redis.from_url(redis_settings.url, decode_responses=True)


async def close_redis(redis: Redis) -> None:
    await redis.aclose()


def get_redis(request: Request) -> Redis:
    return request.app.state.redis


RedisDep = Annotated[Redis, Depends(get_redis)]


def get_redis_storage(redis: RedisDep) -> RedisSecretStorage:
    return RedisSecretStorage(redis=redis)


RedisStorageDep = Annotated[RedisSecretStorage, Depends(get_redis_storage)]


def get_security_service(request: Request) -> SecurityService:
    return request.app.state.security


SecurityServiceDep = Annotated[SecurityService, Depends(get_security_service)]


def get_secret_service(
        storage: RedisStorageDep,
        security_service: SecurityServiceDep
) -> SecretService:
    return SecretService(storage, security_service)


SecretServiceDep = Annotated[SecretService, Depends(get_secret_service)]
