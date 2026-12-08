
from fastapi import APIRouter, HTTPException

from app.services.ai_service import get_ai_service
from app.core.serialization import make_serializable


router = APIRouter(tags=["Safety AI"])


def execute(function, *args):

    try:

        return make_serializable(
            function(*args)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.get("/trekkers/{trekker_id}/fatigue")
def get_fatigue(trekker_id: str):

    return execute(
        get_ai_service().get_fatigue,
        trekker_id
    )


@router.get("/trekkers/{trekker_id}/movement")
def get_movement(trekker_id: str):

    return execute(
        get_ai_service().get_movement,
        trekker_id
    )


@router.get("/trekkers/{trekker_id}/separation")
def get_separation(trekker_id: str):

    return execute(
        get_ai_service().get_separation,
        trekker_id
    )


@router.get("/trekkers/{trekker_id}/safety")
def get_safety(trekker_id: str):

    return execute(
        get_ai_service().get_safety_status,
        trekker_id
    )


@router.get("/groups")
def get_groups():

    return make_serializable(
        get_ai_service().get_groups()
    )
