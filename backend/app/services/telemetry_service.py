
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database.models import (
    Device,
    TrekSession,
    SessionMember,
    GPSObservation,
    utc_now
)


class TelemetryService:

    def ingest(self, db, packet):

        device = db.get(
            Device,
            packet.device_id
        )

        if device is None:
            raise ValueError("Device not registered")

        if not device.is_active:
            raise ValueError("Device is inactive")

        session = db.get(
            TrekSession,
            packet.session_id
        )

        if session is None:
            raise ValueError("Session not found")

        if session.status != "ACTIVE":
            raise ValueError("Session is not active")

        if session.data_source != packet.data_source:
            raise ValueError(
                "Packet and session data sources differ"
            )

        member = db.scalar(
            select(SessionMember).where(
                SessionMember.session_id
                == packet.session_id,
                SessionMember.device_id
                == packet.device_id
            )
        )

        if member is None:
            raise ValueError(
                "Device is not part of this session"
            )

        existing = db.scalar(
            select(GPSObservation).where(
                GPSObservation.packet_id
                == packet.packet_id
            )
        )

        if existing is not None:

            return {
                "status": "DUPLICATE",
                "packet_id": packet.packet_id,
                "stored": False
            }

        observed_at = packet.timestamp.replace(
            tzinfo=None
        )

        received_at = utc_now()

        if observed_at > received_at + timedelta(
            seconds=60
        ):
            raise ValueError(
                "Observation timestamp is in the future"
            )

        observation = GPSObservation(
            packet_id=packet.packet_id,
            session_id=packet.session_id,
            device_id=packet.device_id,
            latitude=packet.latitude,
            longitude=packet.longitude,
            altitude_m=packet.altitude_m,
            speed_mps=packet.speed_mps,
            heading_deg=packet.heading_deg,
            battery_percent=packet.battery_percent,
            gps_accuracy_m=packet.gps_accuracy_m,
            timestamp=observed_at,
            received_at=received_at,
            data_source=packet.data_source
        )

        db.add(observation)

        device.last_seen = received_at

        # Only update battery from the newest
        # observation, not delayed older packets.
        latest_time = db.scalar(
            select(GPSObservation.timestamp)
            .where(
                GPSObservation.device_id
                == packet.device_id
            )
            .order_by(
                GPSObservation.timestamp.desc()
            )
            .limit(1)
        )

        if (
            packet.battery_percent is not None
            and (
                latest_time is None
                or observed_at >= latest_time
            )
        ):
            device.battery_percent = (
                packet.battery_percent
            )

        try:

            db.commit()

        except IntegrityError:

            db.rollback()

            existing = db.scalar(
                select(GPSObservation).where(
                    GPSObservation.packet_id
                    == packet.packet_id
                )
            )

            if existing is not None:

                return {
                    "status": "DUPLICATE",
                    "packet_id": packet.packet_id,
                    "stored": False
                }

            raise

        return {
            "status": "ACCEPTED",
            "packet_id": packet.packet_id,
            "device_id": packet.device_id,
            "session_id": packet.session_id,
            "stored": True,
            "data_source": packet.data_source
        }

    def get_latest(self, db, session_id, device_id):

        observation = db.scalar(
            select(GPSObservation)
            .where(
                GPSObservation.session_id == session_id,
                GPSObservation.device_id == device_id
            )
            .order_by(
                GPSObservation.timestamp.desc(),
                GPSObservation.id.desc()
            )
            .limit(1)
        )

        if observation is None:
            return None

        return self.serialize(observation)

    def get_history(
        self,
        db,
        session_id,
        device_id,
        limit=100
    ):

        observations = db.scalars(
            select(GPSObservation)
            .where(
                GPSObservation.session_id == session_id,
                GPSObservation.device_id == device_id
            )
            .order_by(
                GPSObservation.timestamp.desc(),
                GPSObservation.id.desc()
            )
            .limit(limit)
        ).all()

        return [
            self.serialize(row)
            for row in reversed(observations)
        ]

    def serialize(self, row):

        age = max(
            0,
            (utc_now() - row.timestamp).total_seconds()
        )

        return {
            "packet_id": row.packet_id,
            "session_id": row.session_id,
            "device_id": row.device_id,
            "latitude": row.latitude,
            "longitude": row.longitude,
            "altitude_m": row.altitude_m,
            "speed_mps": row.speed_mps,
            "heading_deg": row.heading_deg,
            "battery_percent": row.battery_percent,
            "gps_accuracy_m": row.gps_accuracy_m,
            "timestamp": row.timestamp.isoformat() + "Z",
            "received_at": row.received_at.isoformat() + "Z",
            "update_age_s": round(age, 2),
            "data_source": row.data_source
        }
