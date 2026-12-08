
import sys
import json

from pathlib import Path

from sqlalchemy import select

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.database.connection import SessionLocal

from app.database.models import (
    User,
    Device,
    Route,
    TrekSession,
    SessionMember,
    utc_now
)


print("\nTREKKO DATABASE SEEDING")
print("=" * 55)


with SessionLocal() as db:

    try:

        route_data = json.loads(
            (
                ROOT /
                "datasets/routes/sample_trek.json"
            ).read_text()
        )

        geojson = json.loads(
            (
                ROOT /
                "datasets/routes/sample_trek.geojson"
            ).read_text()
        )

        route = db.get(Route, "ROUTE-001")

        if route is None:

            route = Route(
                route_id="ROUTE-001",
                name=route_data["route_name"],
                distance_km=route_data[
                    "total_distance_km"
                ],
                elevation_gain_m=route_data[
                    "elevation_gain_m"
                ],
                maximum_altitude_m=route_data[
                    "maximum_altitude_m"
                ],
                geojson=geojson,
                route_data=route_data
            )

            db.add(route)
            db.flush()

        print("Route registered:", route.name)

        session = db.get(
            TrekSession,
            "LIVE-001"
        )

        if session is None:

            session = TrekSession(
                session_id="LIVE-001",
                name="TREKKO Prototype Expedition",
                route_id="ROUTE-001",
                status="ACTIVE",
                data_source="synthetic",
                started_at=utc_now()
            )

            db.add(session)
            db.flush()

        print("Session registered:", session.session_id)

        for i in range(1, 51):

            device_id = f"TRK-{i:03d}"

            email = f"trekker{i:03d}@example.invalid"

            user = db.scalar(
                select(User).where(
                    User.email == email
                )
            )

            if user is None:

                user = User(
                    name=f"Demo Trekker {i}",
                    email=email,
                    experience_level=3,
                    fitness_level=3
                )

                db.add(user)
                db.flush()

            device = db.get(Device, device_id)

            if device is None:

                device = Device(
                    device_id=device_id,
                    user_id=user.id,
                    device_name=f"TREKKO Device {i}",
                    firmware_version="prototype",
                    is_active=True
                )

                db.add(device)
                db.flush()

            member = db.scalar(
                select(SessionMember).where(
                    SessionMember.session_id == "LIVE-001",
                    SessionMember.device_id == device_id
                )
            )

            if member is None:

                member = SessionMember(
                    session_id="LIVE-001",
                    device_id=device_id,
                    role=(
                        "LEADER"
                        if i == 1
                        else "TREKKER"
                    )
                )

                db.add(member)

        db.commit()

        print("Demo users registered: 50")
        print("Virtual devices registered: 50")
        print("Session members registered: 50")
        print("Trek leader: TRK-001")

        print("\nDatabase seeding successful.")

    except Exception:

        db.rollback()
        raise

