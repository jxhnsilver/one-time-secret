from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.config import get_settings
from app.models import Secret
from app.security import SecurityService
from app.services import SecretService

# TODO: Перевести хранилище секретов с in-memory словаря на Redis (источник истины):
#  1. Добавить настройки подключения к Redis (host, port, db) в config.py и .env.
#  2. Создать класс-репозиторий RedisSecretStorage (set с EX/TTL, get, атомарный pop через GETDEL, delete)
#     для инкапсуляции префиксов ключей и JSON-сериализации модели Secret.
#  3. Перевести роуты и методы сервиса на async/await.
#  4. Ошибки подключения к Redis не глушить, замапить RedisError на 503 Service Unavailable.
_secret_storage: dict[str, Secret] = {}


@lru_cache
def get_security_service() -> SecurityService:
    return SecurityService(settings=get_settings().security)


def get_secret_service(
        security_service: Annotated[SecurityService, Depends(get_security_service)]
) -> SecretService:
    return SecretService(_secret_storage, security_service)


SecretServiceDep = Annotated[SecretService, Depends(get_secret_service)]
