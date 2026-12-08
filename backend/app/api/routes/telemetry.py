from fastapi import BackgroundTasks

from app.realtime.connection_manager import (
    manager
)
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.schemas.telemetry import GPSPacket

from app.services.telemetry_service import (
    TelemetryService
)


router = APIRouter(tags=["Live Telemetry"])

service = TelemetryService()


@router.post("/telemetry")
def receive_telemetry(
    packet: GPSPacket,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    try:

        result = service.ingest(db, packet)

        if result["stored"]:

            event = {
                "event": "GPS_UPDATE",
                "session_id": packet.session_id,
                "device_id": packet.device_id,
                "data": packet.model_dump(
                    mode="json"
                )
            }

            background_tasks.add_task(
                manager.broadcast,
                packet.session_id,
                event
            )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )




@router.get("/telemetry/{session_id}/{device_id}/latest")
def latest_telemetry(
    session_id: str,
    device_id: str,
    db: Session = Depends(get_db)
):

    result = service.get_latest(
        db,
        session_id,
        device_id
    )

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="No GPS observations available"
        )

    return result


@router.get("/telemetry/{session_id}/{device_id}/history")
def telemetry_history(
    session_id: str,
    device_id: str,
    limit: int = Query(
        default=100,
        ge=1,
        le=5000
    ),
    db: Session = Depends(get_db)
):

    history = service.get_history(
        db,
        session_id,
        device_id,
        limit
    )

    return {
        "session_id": session_id,
        "device_id": device_id,
        "total_observations": len(history),
        "observations": history
    }
