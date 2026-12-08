
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    BackgroundTasks
)

from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.schemas.checkin import (
    CheckInRequest,
    CheckInResponse
)

from app.services.checkin_service import (
    CheckInService
)

from app.realtime.connection_manager import manager


router = APIRouter(
    prefix="/checkins",
    tags=["Smart Check-in"]
)

service = CheckInService()


@router.post("")
def create_checkin(
    request: CheckInRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    try:

        result = service.create(db, request)

        if not result["duplicate"]:

            background_tasks.add_task(
                manager.broadcast,
                request.session_id,
                {
                    "event": "CHECKIN_REQUESTED",
                    **result
                }
            )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.patch("/{session_id}/{checkin_id}/respond")
def respond_checkin(
    session_id: str,
    checkin_id: int,
    request: CheckInResponse,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    try:

        result = service.respond(
            db,
            session_id,
            checkin_id,
            request
        )

        if not result["duplicate"]:

            background_tasks.add_task(
                manager.broadcast,
                session_id,
                {
                    "event": "CHECKIN_RESPONDED",
                    **result
                }
            )

            if request.response == "NEED_HELP":

                background_tasks.add_task(
                    manager.broadcast,
                    session_id,
                    {
                        "event": "HELP_REQUESTED",
                        "session_id": session_id,
                        "device_id": request.device_id,
                        "priority": "HIGH",
                        "checkin_id": checkin_id
                    }
                )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/{session_id}/{device_id}")
def get_checkins(
    session_id: str,
    device_id: str,
    db: Session = Depends(get_db)
):

    results = service.get_checkins(
        db,
        session_id,
        device_id
    )

    return {
        "session_id": session_id,
        "device_id": device_id,
        "total_checkins": len(results),
        "checkins": results
    }
