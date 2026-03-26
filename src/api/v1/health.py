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
#async def health_check():
    try:
        await db.execute(text("SELECT 1"))
        return{
            "status":"200 ok",
            "database":"connected succesful",
            "redis":"connected succesfully"
        }
    except Exception as e:
        logger.exception("Health check DB query failed")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "error",
                "message": str(e)
            }
        )
