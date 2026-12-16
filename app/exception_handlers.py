from redis.exceptions import RedisError
import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.exceptions import AppError, SecretNotFoundError, InvalidDeleteTokenError, InvalidPassphraseError

logger = logging.getLogger(__name__)

EXCEPTION_STATUS_MAP: dict[type[AppError], int] = {
    SecretNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidDeleteTokenError: status.HTTP_403_FORBIDDEN,
    InvalidPassphraseError: status.HTTP_403_FORBIDDEN,
}


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        status_code = EXCEPTION_STATUS_MAP.get(type(exc))
        if status_code is None:
            logger.error(
                "Unmapped AppError (%s) while processing %s %s",
                type(exc).__name__,
                request.method,
                request.url.path,
                exc_info=exc,
            )
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={"detail": "Internal server error"},
            )

        return JSONResponse(
            status_code=status_code,
            content={"detail": exc.message},
        )

    @app.exception_handler(RedisError)
    def redis_error_handler(request: Request, exc: RedisError) -> JSONResponse:
        logger.error(
            "Redis error (%s) while processing %s %s",
            type(exc).__name__,
            request.method,
            request.url.path,
            exc_info=exc,
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"detail": "Service temporarily unavailable"},
        )

    @app.exception_handler(Exception)
    def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "Unhandled exception while processing %s %s",
            request.method,
            request.url.path,
            exc_info=exc,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error"},
        )
