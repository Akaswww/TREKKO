
import logging

from fastapi import APIRouter, HTTPException

from pydantic import BaseModel, Field

from app.services.ai_service import get_agent
from app.core.serialization import make_serializable


router = APIRouter(tags=["Agentic AI"])

logger = logging.getLogger(__name__)


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    trekker_id: str = Field(
        default="TRK-001",
        pattern=r"^TRK-\d{3}$"
    )


@router.post("/chat")
def chat(request: ChatRequest):

    try:

        result = get_agent().ask(
            question=request.question,
            trekker_id=request.trekker_id
        )

        return make_serializable(result)

    except ConnectionError:

        raise HTTPException(
            status_code=503,
            detail="Local Ollama service is unavailable"
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception("Chat request failed")

        raise HTTPException(
            status_code=500,
            detail="Assistant request failed"
        )
