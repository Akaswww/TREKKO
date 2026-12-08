
from datetime import timezone

import pandas as pd

from sqlalchemy import select

from app.database.connection import SessionLocal

from app.database.models import (
    GPSObservation,
    SessionMember,
    TrekSession,
    Route,
    utc_now
)


class LiveDataProvider:

    def __init__(self, session_id="LIVE-001"):

        self.session_id = session_id

    @property
    def current_time(self):

        return utc_now().replace(
            tzinfo=timezone.utc
        ).timestamp()

    def get_group_observations(self):

        with SessionLocal() as db:

            rows = db.scalars(
                select(GPSObservation)
                .where(
                    GPSObservation.session_id
                    == self.session_id
                )
                .order_by(
                    GPSObservation.timestamp,
                    GPSObservation.id
                )
            ).all()

            records = []

            for row in rows:

                records.append({
                    "session_id": row.session_id,
                    "trekker_id": row.device_id,
                    "latitude": row.latitude,
                    "longitude": row.longitude,
                    "altitude_m": row.altitude_m,
                    "speed_mps": row.speed_mps,
                    "heading_deg": row.heading_deg,
                    "battery_percent": row.battery_percent,
                    "timestamp": row.timestamp.replace(
                        tzinfo=timezone.utc
                    ).timestamp(),
                    "data_source": row.data_source
                })

        columns = [
            "session_id",
            "trekker_id",
            "latitude",
            "longitude",
            "altitude_m",
            "speed_mps",
            "heading_deg",
            "battery_percent",
            "timestamp",
            "data_source"
        ]

        return pd.DataFrame(
            records,
            columns=columns
        )

    def get_history(self, trekker_id):

        df = self.get_group_observations()

        history = df[
            df["trekker_id"] == trekker_id
        ].sort_values("timestamp")

        if history.empty:
            raise ValueError(
                "No GPS observations available"
            )

        return history.reset_index(drop=True)

    def get_latest(self, trekker_id):

        return self.get_history(
            trekker_id
        ).iloc[-1]

    def get_members(self):

        with SessionLocal() as db:

            return list(
                db.scalars(
                    select(SessionMember.device_id)
                    .where(
                        SessionMember.session_id
                        == self.session_id
                    )
                ).all()
            )

    def get_route(self):

        with SessionLocal() as db:

            session = db.get(
                TrekSession,
                self.session_id
            )

            if session is None:
                raise ValueError("Session not found")

            route = db.get(
                Route,
                session.route_id
            )

            if route is None:
                raise ValueError("Route unavailable")

            return route.route_data
