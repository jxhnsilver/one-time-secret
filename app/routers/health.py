import logging

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError

from app.dependencies import RedisDep

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/live", status_code=status.HTTP_200_OK)
async def liveness_check():
    return {"status": "alive"}


@router.get("/ready")
async def readiness_check(redis: RedisDep):
    checks: dict[str, str] = {}
    is_healthy = True

    try:
        await redis.ping()
        checks["redis"] = "ok"
    except RedisError:
        logger.error("Readiness check failed: cannot connect to Redis")
        checks["redis"] = "unavailable"
        is_healthy = False

    status_code = status.HTTP_200_OK if is_healthy else status.HTTP_503_SERVICE_UNAVAILABLE

    return JSONResponse(
        status_code=status_code,
        content={
            "status": "ready" if is_healthy else "degraded",
            "checks": checks,
        },
    )
