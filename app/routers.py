from fastapi import APIRouter, status

from app.config import settings
from app.schemas import SecretCreateRequest, SecretCreateResponse
from app.security import SecurityService
from app.services import secret_storage, SecretService

router = APIRouter(prefix="/secrets", tags=["Secrets"])

security_service = SecurityService(settings=settings.security)
secret_service = SecretService(secret_storage, security_service)

@router.post("", response_model=SecretCreateResponse, status_code=status.HTTP_201_CREATED)
def create_secret(payload: SecretCreateRequest) -> SecretCreateResponse:
    return secret_service.create_secret(payload)
