from redis.asyncio import Redis

from app.models import Secret

KEY_PREFIX = "secret"


class RedisSecretStorage:
    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    @staticmethod
    def _build_key(secret_id: str) -> str:
        return f"{KEY_PREFIX}:{secret_id}"

    async def save(self, secret: Secret, ttl_seconds: int) -> None:
        key = self._build_key(secret.id)
        serialized = secret.model_dump_json()
        await self._redis.set(key, serialized, ex=ttl_seconds)

    async def get(self, secret_id: str) -> Secret | None:
        key = self._build_key(secret_id)
        raw_secret = await self._redis.get(key)
        if raw_secret is None:
            return None
        return Secret.model_validate_json(raw_secret)

    async def pop(self, secret_id: str) -> Secret | None:
        key = self._build_key(secret_id)
        raw_secret = await self._redis.getdel(key)
        if raw_secret is None:
            return None
        return Secret.model_validate_json(raw_secret)

    async def delete(self, secret_id: str) -> bool:
        key = self._build_key(secret_id)
        deleted_count = await self._redis.delete(key)
        return deleted_count > 0
