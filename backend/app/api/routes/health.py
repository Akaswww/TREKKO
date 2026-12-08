
from fastapi import APIRouter

from app.core.config import settings


router = APIRouter(tags=["System"])


@router.get("/health")
def health_check():

    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "data_mode": settings.DATA_MODE,
        "gps_update_interval_seconds": (
            settings.GPS_UPDATE_INTERVAL
        )
    }
