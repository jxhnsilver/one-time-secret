import logging

from fastapi import FastAPI, status

from app import routers
from app.exception_handlers import register_exception_handlers

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
app = FastAPI(
    title="One-Time Secret API",
    description="Сервис одноразовых зашифрованных секретов"
)

register_exception_handlers(app)

app.include_router(routers.router)


@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
def healthcheck():
    return {"status": "healthy"}
