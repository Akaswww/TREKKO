
from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect
)

from starlette.concurrency import run_in_threadpool

from app.database.connection import SessionLocal

from app.database.models import TrekSession

from app.realtime.connection_manager import (
    manager
)


router = APIRouter(tags=["Real-time"])


def session_exists(session_id):

    with SessionLocal() as db:

        return db.get(
            TrekSession,
            session_id
        ) is not None


@router.websocket("/ws/{session_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    session_id: str
):

    exists = await run_in_threadpool(
        session_exists,
        session_id
    )

    if not exists:

        await websocket.close(code=1008)
        return

    await manager.connect(
        websocket,
        session_id
    )

    try:

        await websocket.send_json({
            "event": "CONNECTED",
            "session_id": session_id,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        })

        while True:

            message = await websocket.receive_text()

            if message == "ping":

                await websocket.send_json({
                    "event": "PONG"
                })

    except WebSocketDisconnect:

        pass

    finally:

        manager.disconnect(
            websocket,
            session_id
        )
