
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    JSON,
    Index,
    UniqueConstraint
)

from .connection import Base


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


# 1. USER PROFILES

class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    name = Column(String(100), nullable=False)

    email = Column(
        String(255),
        unique=True,
        nullable=False
    )

    experience_level = Column(Integer, default=1)

    fitness_level = Column(Integer, default=3)

    created_at = Column(DateTime, default=utc_now)


# 2. HARDWARE DEVICES

class Device(Base):

    __tablename__ = "devices"

    device_id = Column(
        String(30),
        primary_key=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    device_name = Column(String(100))

    battery_percent = Column(Float, nullable=True)

    firmware_version = Column(String(30))

    last_seen = Column(DateTime, nullable=True)

    is_active = Column(Boolean, default=True)


# 3. TREKKING ROUTES

class Route(Base):

    __tablename__ = "routes"

    route_id = Column(
        String(50),
        primary_key=True
    )

    name = Column(String(200), nullable=False)

    distance_km = Column(Float)

    elevation_gain_m = Column(Float)

    maximum_altitude_m = Column(Float)

    geojson = Column(JSON, nullable=False)

    route_data = Column(JSON, nullable=False)

    created_at = Column(DateTime, default=utc_now)


# 4. TREKKING SESSIONS

class TrekSession(Base):

    __tablename__ = "trek_sessions"

    session_id = Column(
        String(50),
        primary_key=True
    )

    name = Column(String(200), nullable=False)

    route_id = Column(
        String(50),
        ForeignKey("routes.route_id"),
        nullable=True
    )

    status = Column(String(30), default="PLANNED")

    data_source = Column(
        String(30),
        default="synthetic"
    )

    started_at = Column(DateTime, nullable=True)

    ended_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=utc_now)


# 5. SESSION MEMBERS

class SessionMember(Base):

    __tablename__ = "session_members"

    id = Column(Integer, primary_key=True)

    session_id = Column(
        String(50),
        ForeignKey("trek_sessions.session_id"),
        nullable=False
    )

    device_id = Column(
        String(30),
        ForeignKey("devices.device_id"),
        nullable=False
    )

    role = Column(String(30), default="TREKKER")

    joined_at = Column(DateTime, default=utc_now)

    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "device_id",
            name="uq_session_device"
        ),
    )


# 6. GPS TELEMETRY

class GPSObservation(Base):

    __tablename__ = "gps_observations"

    id = Column(Integer, primary_key=True)

    packet_id = Column(
        String(64),
        unique=True,
        nullable=False
    )

    session_id = Column(
        String(50),
        ForeignKey("trek_sessions.session_id"),
        nullable=False
    )

    device_id = Column(
        String(30),
        ForeignKey("devices.device_id"),
        nullable=False
    )

    latitude = Column(Float(precision=53), nullable=False)

    longitude = Column(Float(precision=53), nullable=False)

    altitude_m = Column(Float, nullable=True)

    speed_mps = Column(Float, nullable=True)

    heading_deg = Column(Float, nullable=True)

    battery_percent = Column(Float, nullable=True)

    gps_accuracy_m = Column(Float, nullable=True)

    timestamp = Column(DateTime, nullable=False)

    received_at = Column(DateTime, default=utc_now)

    data_source = Column(
        String(30),
        default="synthetic"
    )

    __table_args__ = (
        Index(
            "idx_gps_session_device_time",
            "session_id",
            "device_id",
            "timestamp"
        ),
    )


# 7. NETWORK TELEMETRY

class NetworkTelemetry(Base):

    __tablename__ = "network_telemetry"

    id = Column(Integer, primary_key=True)

    session_id = Column(
        String(50),
        ForeignKey("trek_sessions.session_id"),
        nullable=False
    )

    source_node = Column(String(30), nullable=False)

    target_node = Column(String(30), nullable=False)

    packet_id = Column(String(64))

    distance_m = Column(Float, nullable=True)

    rssi_dbm = Column(Float, nullable=True)

    snr_db = Column(Float, nullable=True)

    delivery_success = Column(Boolean, nullable=True)

    hop_count = Column(Integer, default=0)

    timestamp = Column(DateTime, default=utc_now)

    __table_args__ = (
        Index(
            "idx_network_link_time",
            "session_id",
            "source_node",
            "target_node",
            "timestamp"
        ),
    )


# 8. SAFETY ALERTS

class SafetyAlert(Base):

    __tablename__ = "safety_alerts"

    id = Column(Integer, primary_key=True)

    session_id = Column(
        String(50),
        ForeignKey("trek_sessions.session_id"),
        nullable=False
    )

    device_id = Column(
        String(30),
        ForeignKey("devices.device_id"),
        nullable=False
    )

    alert_type = Column(String(60), nullable=False)

    priority = Column(String(20), nullable=False)

    message = Column(Text)

    details = Column(JSON)

    status = Column(String(30), default="OPEN")

    created_at = Column(DateTime, default=utc_now)

    resolved_at = Column(DateTime, nullable=True)


# 9. SMART CHECK-INS

class CheckIn(Base):

    __tablename__ = "checkins"

    id = Column(Integer, primary_key=True)

    session_id = Column(
        String(50),
        ForeignKey("trek_sessions.session_id"),
        nullable=False
    )

    device_id = Column(
        String(30),
        ForeignKey("devices.device_id"),
        nullable=False
    )

    reason = Column(String(200))

    status = Column(String(30), default="PENDING")

    response = Column(Text, nullable=True)

    requested_at = Column(DateTime, default=utc_now)

    responded_at = Column(DateTime, nullable=True)


# 10. SOS EVENTS

class SOSEvent(Base):

    __tablename__ = "sos_events"

    id = Column(Integer, primary_key=True)

    packet_id = Column(
        String(64),
        unique=True,
        nullable=False
    )

    session_id = Column(
        String(50),
        ForeignKey("trek_sessions.session_id"),
        nullable=False
    )

    device_id = Column(
        String(30),
        ForeignKey("devices.device_id"),
        nullable=False
    )

    latitude = Column(Float(precision=53), nullable=True)

    longitude = Column(Float(precision=53), nullable=True)

    message = Column(Text)

    status = Column(String(30), default="ACTIVE")

    created_at = Column(DateTime, default=utc_now)

    acknowledged_at = Column(DateTime, nullable=True)

    resolved_at = Column(DateTime, nullable=True)


# 11. AI CHAT HISTORY

class ChatHistory(Base):

    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True)

    session_id = Column(
        String(50),
        ForeignKey("trek_sessions.session_id"),
        nullable=True
    )

    device_id = Column(
        String(30),
        ForeignKey("devices.device_id"),
        nullable=True
    )

    question = Column(Text, nullable=False)

    answer = Column(Text, nullable=False)

    selected_tool = Column(String(50))

    tool_result = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=utc_now)
