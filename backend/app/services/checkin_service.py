
from sqlalchemy import select

from app.database.models import (
    CheckIn,
    SessionMember,
    TrekSession,
    SafetyAlert,
    utc_now
)


class CheckInService:

    def create(self, db, request):

        session = db.get(
            TrekSession,
            request.session_id
        )

        if session is None or session.status != "ACTIVE":
            raise ValueError("Active session not found")

        member = db.scalar(
            select(SessionMember).where(
                SessionMember.session_id
                == request.session_id,

                SessionMember.device_id
                == request.device_id
            )
        )

        if member is None:
            raise ValueError("Device is not a session member")

        existing = db.scalar(
            select(CheckIn)
            .where(
                CheckIn.session_id == request.session_id,
                CheckIn.device_id == request.device_id,
                CheckIn.reason == request.reason,
                CheckIn.status == "PENDING"
            )
            .order_by(CheckIn.id.desc())
            .limit(1)
        )

        if existing is not None:

            return {
                **self.serialize(existing),
                "duplicate": True
            }

        checkin = CheckIn(
            session_id=request.session_id,
            device_id=request.device_id,
            reason=request.reason,
            status="PENDING"
        )

        db.add(checkin)
        db.commit()
        db.refresh(checkin)

        return {
            **self.serialize(checkin),
            "duplicate": False
        }

    def respond(
        self,
        db,
        session_id,
        checkin_id,
        request
    ):

        checkin = db.get(
            CheckIn,
            checkin_id
        )

        if (
            checkin is None
            or checkin.session_id != session_id
        ):
            raise ValueError("Check-in not found")

        if checkin.device_id != request.device_id:
            raise ValueError("Device identity mismatch")

        if checkin.status != "PENDING":

            if checkin.response != request.response:
                raise ValueError(
                    "Check-in already answered"
                )

            return {
                **self.serialize(checkin),
                "duplicate": True
            }

        checkin.response = request.response

        checkin.status = "RESPONDED"

        checkin.responded_at = utc_now()

        if request.response == "NEED_HELP":

            alert = SafetyAlert(
                session_id=session_id,
                device_id=request.device_id,
                alert_type="HELP_REQUESTED",
                priority="HIGH",
                message="Trekker requested assistance",
                status="OPEN",
                details={
                    "checkin_id": checkin.id,
                    "response": request.response
                }
            )

            db.add(alert)

        db.commit()
        db.refresh(checkin)

        return {
            **self.serialize(checkin),
            "duplicate": False
        }

    def get_checkins(
        self,
        db,
        session_id,
        device_id
    ):

        rows = db.scalars(
            select(CheckIn)
            .where(
                CheckIn.session_id == session_id,
                CheckIn.device_id == device_id
            )
            .order_by(CheckIn.id.desc())
            .limit(100)
        ).all()

        return [
            self.serialize(row)
            for row in rows
        ]

    def serialize(self, row):

        return {
            "checkin_id": row.id,
            "session_id": row.session_id,
            "device_id": row.device_id,
            "reason": row.reason,
            "status": row.status,
            "response": row.response,
            "requested_at": (
                row.requested_at.isoformat() + "Z"
            ),
            "responded_at": (
                row.responded_at.isoformat() + "Z"
                if row.responded_at
                else None
            )
        }
