
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy import select

from sqlalchemy.orm import Session

from app.database.connection import get_db

from app.database.models import (
    SafetyAlert,
    utc_now
)


router = APIRouter(
    prefix="/alerts",
    tags=["Safety Alerts"]
)


def serialize_alert(alert):

    return {
        "alert_id": alert.id,
        "session_id": alert.session_id,
        "device_id": alert.device_id,
        "alert_type": alert.alert_type,
        "priority": alert.priority,
        "message": alert.message,
        "details": alert.details,
        "status": alert.status,
        "created_at": (
            alert.created_at.isoformat() + "Z"
        ),
        "resolved_at": (
            alert.resolved_at.isoformat() + "Z"
            if alert.resolved_at
            else None
        )
    }


@router.get("/{session_id}")
def get_alerts(
    session_id: str,
    status: str | None = None,
    limit: int = Query(
        default=100,
        ge=1,
        le=500
    ),
    db: Session = Depends(get_db)
):

    query = select(SafetyAlert).where(
        SafetyAlert.session_id == session_id
    )

    if status is not None:

        query = query.where(
            SafetyAlert.status == status.upper()
        )

    alerts = db.scalars(
        query.order_by(
            SafetyAlert.created_at.desc()
        ).limit(limit)
    ).all()

    return {
        "session_id": session_id,
        "total_alerts": len(alerts),
        "alerts": [
            serialize_alert(alert)
            for alert in alerts
        ]
    }


@router.patch("/{session_id}/{alert_id}/resolve")
def resolve_alert(
    session_id: str,
    alert_id: int,
    db: Session = Depends(get_db)
):

    alert = db.scalar(
        select(SafetyAlert).where(
            SafetyAlert.id == alert_id,
            SafetyAlert.session_id == session_id
        )
    )

    if alert is None:

        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    if alert.status != "RESOLVED":

        alert.status = "RESOLVED"

        alert.resolved_at = utc_now()

        db.commit()

        db.refresh(alert)

    return serialize_alert(alert)
