
from fastapi import APIRouter, HTTPException

from app.services.ai_service import get_ai_service
from app.core.serialization import make_serializable


router = APIRouter(tags=["Navigation AI"])


@router.get("/trekkers")
def get_trekkers():

    return make_serializable(
        get_ai_service().get_trekkers()
    )


@router.get("/trekkers/{trekker_id}/location")
def get_location(trekker_id: str):

    try:

        return make_serializable(
            get_ai_service().get_location(trekker_id)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.get("/trekkers/{trekker_id}/eta")
def get_eta(trekker_id: str):

    try:

        return make_serializable(
            get_ai_service().get_eta(trekker_id)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
