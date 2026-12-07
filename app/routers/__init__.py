from fastapi import APIRouter

from app.routers import health, secrets

router = APIRouter()
router.include_router(health.router)
router.include_router(secrets.router)
