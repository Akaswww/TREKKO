
from pydantic import BaseModel, Field


class TextMessageRequest(BaseModel):

    session_id: str = Field(
        default="LIVE-001",
        min_length=1,
        max_length=50
    )

    source_node: str = Field(
        pattern=r"^TRK-\d{3}$"
    )

    destination_node: str = Field(
        pattern=r"^TRK-\d{3}$"
    )

    text: str = Field(
        min_length=1,
        max_length=160
    )
