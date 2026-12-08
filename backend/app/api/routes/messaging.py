
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    BackgroundTasks
)

from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.schemas.messaging import TextMessageRequest

from app.services.messaging_service import MessagingService

from app.realtime.connection_manager import manager


router = APIRouter(
    prefix="/messages",
    tags=["Offline Messaging"]
)

service = MessagingService()


@router.post("")
def send_message(
    request: TextMessageRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    try:

        result = service.send_message(
            db,
            request
        )

        background_tasks.add_task(
            manager.broadcast,
            request.session_id,
            {
                "event": "MESSAGE_QUEUED",
                "session_id": request.session_id,
                "message_id": result["message_id"],
                "status": "PENDING"
            }
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/{session_id}/{device_id}")
def get_messages(
    session_id: str,
    device_id: str,
    db: Session = Depends(get_db)
):

    try:

        service.validate_member(
            db,
            session_id,
            device_id
        )

        messages = service.get_messages(
            session_id,
            device_id
        )

        return {
            "session_id": session_id,
            "device_id": device_id,
            "total_messages": len(messages),
            "messages": messages
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
