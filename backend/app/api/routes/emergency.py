
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    BackgroundTasks
)

from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.schemas.emergency import (
    SOSRequest,
    SOSAcknowledgement
)

from app.services.emergency_service import (
    EmergencyService
)

from app.realtime.connection_manager import manager


router = APIRouter(
    prefix="/emergency",
    tags=["Emergency SOS"]
)

service = EmergencyService()


@router.post("/sos")
def activate_sos(
    request: SOSRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    try:

        result = service.activate(db, request)

        if not result["duplicate"]:

            background_tasks.add_task(
                manager.broadcast,
                request.session_id,
                {
                    "event": "SOS_ACTIVATED",
                    "priority": "CRITICAL",
                    **result
                }
            )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/sos/{session_id}")
def get_sos_events(
    session_id: str,
    db: Session = Depends(get_db)
):

    events = service.get_events(
        db,
        session_id
    )

    return {
        "session_id": session_id,
        "total_events": len(events),
        "events": events
    }


@router.patch("/sos/{session_id}/{sos_id}/acknowledge")
def acknowledge_sos(
    session_id: str,
    sos_id: int,
    request: SOSAcknowledgement,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    try:

        result = service.acknowledge(
            db,
            session_id,
            sos_id,
            request.device_id
        )

        background_tasks.add_task(
            manager.broadcast,
            session_id,
            {
                "event": "SOS_ACKNOWLEDGED",
                **result
            }
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
