from fastapi import FastAPI, status

from app import routers

app = FastAPI(
    title="One-Time Secret API",
    description="Сервис одноразовых зашифрованных секретов"
)

app.include_router(routers.router)


@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
def healthcheck():
    return {"status": "healthy"}
