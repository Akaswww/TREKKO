
import logging

from functools import lru_cache

from fastapi import APIRouter, HTTPException

from pydantic import BaseModel, Field

from app.ai.agents.live_agent import LiveTrekkingAgent


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/live",
    tags=["Live Agentic AI"]
)


class LiveChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    trekker_id: str = Field(
        default="TRK-001",
        pattern=r"^TRK-\d{3}$"
    )


@lru_cache(maxsize=1)
def get_live_agent():

    return LiveTrekkingAgent()


@router.post("/chat")
def live_chat(request: LiveChatRequest):

    try:

        return get_live_agent().ask(
            request.question,
            request.trekker_id
        )

    except ConnectionError:

        raise HTTPException(
            status_code=503,
            detail="Local Ollama service unavailable"
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception("Live assistant failed")

        raise HTTPException(
            status_code=500,
            detail="Live assistant request failed"
        )
