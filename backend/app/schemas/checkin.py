
from typing import Literal

from pydantic import BaseModel, Field


class CheckInRequest(BaseModel):

    session_id: str = "LIVE-001"

    device_id: str = Field(
        pattern=r"^TRK-\d{3}$"
    )

    reason: str = Field(
        min_length=1,
        max_length=200
    )


class CheckInResponse(BaseModel):

    device_id: str = Field(
        pattern=r"^TRK-\d{3}$"
    )

    response: Literal[
        "I_AM_OK",
        "RESTING",
        "NEED_HELP"
    ]
