from typing import Annotated
from fastapi import APIRouter, status, Header

from app.dependencies import SecretServiceDep
from app.schemas import SecretCreateRequest, SecretCreateResponse, SecretMetaDataResponse, SecretRevealResponse

router = APIRouter(prefix="/secrets", tags=["Secrets"])


@router.post("", response_model=SecretCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_secret(payload: SecretCreateRequest, service: SecretServiceDep) -> SecretCreateResponse:
    return await service.create_secret(payload)


@router.get("/{secret_id}", response_model=SecretMetaDataResponse, status_code=status.HTTP_200_OK)
async def get_secret_metadata(secret_id: str, service: SecretServiceDep) -> SecretMetaDataResponse:
    return await service.get_metadata(secret_id)


@router.post("/{secret_id}/reveal", response_model=SecretRevealResponse, status_code=status.HTTP_200_OK)
async def get_secret_reveal(secret_id: str, service: SecretServiceDep) -> SecretRevealResponse:
    return await service.reveal_secret(secret_id)


@router.delete(
    "/{secret_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        status.HTTP_403_FORBIDDEN: {
            "description": "Invalid delete token",
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "Secret not found, already deleted, or expired",
        }})
async def delete_secret(
        secret_id: str,
        x_delete_token: Annotated[str, Header(alias="X-Delete-Token", min_length=1, max_length=128)],
        service: SecretServiceDep
) -> None:
    await service.delete_secret(secret_id, x_delete_token)
