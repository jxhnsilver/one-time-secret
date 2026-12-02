from fastapi import FastAPI, status

app = FastAPI(
    title="One-Time Secret API",
    description="Сервис одноразовых зашифрованных секретов"
)


@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
def healthcheck():
    return {"status": "healthy"}
