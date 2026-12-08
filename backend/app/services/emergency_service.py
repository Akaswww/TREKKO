
from sqlalchemy import select

from app.database.models import (
    SOSEvent,
    GPSObservation,
    SessionMember,
    TrekSession,
    utc_now
)

from app.communication.packet import MessagePacket
from app.communication.message_store import MessageStore


class EmergencyService:

    def __init__(self):

        self.store = MessageStore()

    def activate(self, db, request):

        session = db.get(
            TrekSession,
            request.session_id
        )

        if session is None or session.status != "ACTIVE":
            raise ValueError("Active session not found")

        member = db.scalar(
            select(SessionMember).where(
                SessionMember.session_id == request.session_id,
                SessionMember.device_id == request.device_id
            )
        )

        if member is None:
            raise ValueError("Device is not a session member")

        existing = db.scalar(
            select(SOSEvent).where(
                SOSEvent.packet_id == request.packet_id
            )
        )

        if existing is not None:

            if (
                existing.session_id != request.session_id
                or existing.device_id != request.device_id
            ):
                raise ValueError("Packet ID conflict")

            return {
                **self.serialize(existing),
                "duplicate": True
            }

        leader = db.scalar(
            select(SessionMember)
            .where(
                SessionMember.session_id == request.session_id,
                SessionMember.role == "LEADER",
                SessionMember.device_id != request.device_id
            )
            .order_by(SessionMember.id)
            .limit(1)
        )

        latest = db.scalar(
            select(GPSObservation)
            .where(
                GPSObservation.session_id == request.session_id,
                GPSObservation.device_id == request.device_id
            )
            .order_by(
                GPSObservation.timestamp.desc(),
                GPSObservation.id.desc()
            )
            .limit(1)
        )

        latitude = None
        longitude = None
        location_age = None

        if latest is not None:

            latitude = latest.latitude
            longitude = latest.longitude

            location_age = max(
                0,
                (utc_now() - latest.timestamp).total_seconds()
            )

        emergency = SOSEvent(
            packet_id=request.packet_id,
            session_id=request.session_id,
            device_id=request.device_id,
            latitude=latitude,
            longitude=longitude,
            message=request.message,
            status="ACTIVE"
        )

        db.add(emergency)
        db.commit()
        db.refresh(emergency)

        delivery_status = "NOT_QUEUED"
        message_id = None

        if leader is not None:

            packet = MessagePacket.create(
                source_node=request.device_id,
                destination_node=leader.device_id,
                message_type="SOS",
                payload={
                    "session_id": request.session_id,
                    "sos_id": emergency.id,
                    "latitude": latitude,
                    "longitude": longitude,
                    "location_age_s": location_age,
                    "text": request.message
                }
            )

            try:

                if self.store.enqueue(packet):

                    delivery_status = "PENDING"
                    message_id = packet.message_id

            except Exception:

                delivery_status = "QUEUE_ERROR"

        return {
            **self.serialize(emergency),
            "duplicate": False,
            "message_id": message_id,
            "delivery_status": delivery_status,
            "destination_node": (
                leader.device_id if leader else None
            ),
            "location_age_s": location_age,
            "location_is_stale": (
                location_age is None
                or location_age >= 90
            ),
            "data_source": session.data_source
        }

    def acknowledge(
        self,
        db,
        session_id,
        sos_id,
        device_id
    ):

        member = db.scalar(
            select(SessionMember).where(
                SessionMember.session_id == session_id,
                SessionMember.device_id == device_id,
                SessionMember.role == "LEADER"
            )
        )

        if member is None:
            raise ValueError(
                "Only a session leader can acknowledge SOS"
            )

        emergency = db.get(SOSEvent, sos_id)

        if (
            emergency is None
            or emergency.session_id != session_id
        ):
            raise ValueError("SOS event not found")

        if emergency.device_id == device_id:
            raise ValueError("Cannot acknowledge your own SOS")

        if emergency.status == "ACTIVE":

            emergency.status = "ACKNOWLEDGED"
            emergency.acknowledged_at = utc_now()

            db.commit()
            db.refresh(emergency)

        return self.serialize(emergency)

    def get_events(self, db, session_id):

        events = db.scalars(
            select(SOSEvent)
            .where(
                SOSEvent.session_id == session_id
            )
            .order_by(SOSEvent.created_at.desc())
        ).all()

        return [
            self.serialize(event)
            for event in events
        ]

    def serialize(self, event):

        return {
            "sos_id": event.id,
            "packet_id": event.packet_id,
            "session_id": event.session_id,
            "device_id": event.device_id,
            "latitude": event.latitude,
            "longitude": event.longitude,
            "message": event.message,
            "status": event.status,
            "created_at": (
                event.created_at.isoformat() + "Z"
            ),
            "acknowledged_at": (
                event.acknowledged_at.isoformat() + "Z"
                if event.acknowledged_at
                else None
            )
        }
