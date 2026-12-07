from fastapi import APIRouter, status

from app.dependencies import SecretServiceDep
from app.schemas import SecretCreateRequest, SecretCreateResponse, SecretMetaDataResponse, SecretRevealResponse

router = APIRouter(prefix="/secrets", tags=["Secrets"])


@router.post("", response_model=SecretCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_secret(payload: SecretCreateRequest, service: SecretServiceDep) -> SecretCreateResponse:
    return await service.create_secret(payload)


@router.get("/{secret_id}", response_model=SecretMetaDataResponse, status_code=status.HTTP_200_OK)
async def get_secret_metadata(secret_id: str, service: SecretServiceDep) -> SecretMetaDataResponse:
    return await service.get_metadata(secret_id)


@router.get("/{secret_id}/reveal", response_model=SecretRevealResponse, status_code=status.HTTP_200_OK)
async def get_secret_reveal(secret_id: str, service: SecretServiceDep) -> SecretRevealResponse:
    return await service.reveal_secret(secret_id)


# TODO: Реализовать защиту удаления секрета по токену владельца (X-Delete-Token):
#  1. При создании секрета (POST):
#     - сгенерировать отдельный случайный delete_token;
#     - сохранить его в хранилище внутри записи вместе с зашифрованным секретом;
#     - вернуть delete_token в ответе клиенту, чтобы он мог удалить секрет позже.
#  2. При удалении секрета (DELETE):
#     - принять токен из HTTP-заголовка X-Delete-Token;
#     - найти запись в хранилище по secret_id без удаления (если нет или истек TTL — вернуть 404);
#     - безопасно сравнить переданный токен с сохраненным;
#     - если токен не совпал — выбросить ошибку доступа (403) и оставить секрет в хранилище;
#     - если совпал — удалить запись из хранилища и вернуть 204.
@router.delete("/{secret_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_secret(secret_id: str, service: SecretServiceDep) -> None:
    await service.delete_secret(secret_id)
