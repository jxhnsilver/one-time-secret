import logging

from fastapi import FastAPI, status

from app import routers
from app.config import get_settings
from app.exception_handlers import register_exception_handlers

settings = get_settings()

logging.basicConfig(
    level=logging.INFO if settings.is_production else logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)
app = FastAPI(
    title="One-Time Secret API",
    description="Сервис одноразовых зашифрованных секретов",
    debug=not settings.is_production,
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json",
)

logger.info(
    "Starting application | env=%s | debug=%s | docs=%s",
    settings.environment.value,
    app.debug,
    "disabled" if settings.is_production else "enabled",
)

register_exception_handlers(app)

app.include_router(routers.router)


@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
def healthcheck():
    return {"status": "healthy"}
