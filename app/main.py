import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.dependencies import close_redis, create_redis
from app.exception_handlers import register_exception_handlers

from app.routers import router
from app.security import SecurityService

settings = get_settings()

logging.basicConfig(
    level=logging.INFO if settings.is_production else logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    app.state.redis = create_redis()
    app.state.security = SecurityService(settings=settings.security)
    yield
    await close_redis(app.state.redis)


app = FastAPI(
    title="One-Time Secret API",
    description="Сервис одноразовых зашифрованных секретов",
    debug=not settings.is_production,
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.include_router(router=router)
