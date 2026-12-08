
from pydantic import BaseModel, Field


class SOSRequest(BaseModel):

    session_id: str = Field(
        default="LIVE-001",
        min_length=1,
        max_length=50
    )

    device_id: str = Field(
        pattern=r"^TRK-\d{3}$"
    )

    packet_id: str = Field(
        min_length=1,
        max_length=64
    )

    message: str = Field(
        default="Emergency assistance requested",
        max_length=160
    )


class SOSAcknowledgement(BaseModel):

    device_id: str = Field(
        pattern=r"^TRK-\d{3}$"
    )
