"""Planned module: telemetry. Not implemented yet."""

from datetime import datetime, timezone
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    ConfigDict
)


class GPSPacket(BaseModel):

    model_config = ConfigDict(
        allow_inf_nan=False
    )

    packet_id: str = Field(
        min_length=1,
        max_length=64
    )

    session_id: str = Field(
        min_length=1,
        max_length=50
    )

    device_id: str = Field(
        pattern=r"^TRK-\d{3}$"
    )

    latitude: float = Field(
        ge=-90,
        le=90
    )

    longitude: float = Field(
        ge=-180,
        le=180
    )

    altitude_m: float | None = None

    speed_mps: float | None = Field(
        default=None,
        ge=0
    )

    heading_deg: float | None = Field(
        default=None,
        ge=0,
        lt=360
    )

    battery_percent: float | None = Field(
        default=None,
        ge=0,
        le=100
    )

    gps_accuracy_m: float | None = Field(
        default=None,
        ge=0
    )

    timestamp: datetime

    data_source: Literal[
        "synthetic",
        "hardware"
    ] = "synthetic"

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value):

        if value.tzinfo is None:
            raise ValueError(
                "Timestamp must include timezone"
            )

        return value.astimezone(
            timezone.utc
        )
