import logging
from fastapi.responses import JSONResponse

from fastapi import routing,APIRouter
from fastapi import FastAPI, Depends,status
from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy import text

from src.dependencies import get_db

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    db_status = "error"
    redis_status = "error"
    
    try:
        await db.execute(text("SELECT 1"))
        db_status = "connected successful"
    except Exception as e:
        logger.exception("Health check DB query failed")
        db_status = f"error: {str(e)}"

    from src.shared.cache.redis_client import verify_connection
    if await verify_connection():
        redis_status = "connected successfully"
    else:
        redis_status = "error: connection failed"

    status_code = status.HTTP_200_OK
    if "error" in db_status or "error" in redis_status:
        status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return JSONResponse(
        status_code=status_code,
        content={
            "status": "ok" if status_code == 200 else "error",
            "database": db_status,
            "redis": redis_status
        }
    )
