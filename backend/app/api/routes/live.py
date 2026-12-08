
from functools import lru_cache

from fastapi import APIRouter, HTTPException

from app.services.live_ai_service import (
    LiveAIService
)

from app.core.serialization import (
    make_serializable
)


router = APIRouter(
    prefix="/live",
    tags=["Live AI Intelligence"]
)


@lru_cache(maxsize=1)
def get_service():

    return LiveAIService()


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


@router.get("/trekkers")
def trekkers():

    return execute(
        get_service().get_trekkers
    )


@router.get("/trekkers/{trekker_id}/location")
def location(trekker_id: str):

    return execute(
        get_service().get_location,
        trekker_id
    )


@router.get("/trekkers/{trekker_id}/deviation")
def deviation(trekker_id: str):

    return execute(
        get_service().get_route_deviation,
        trekker_id
    )


@router.get("/trekkers/{trekker_id}/safety")
def safety(trekker_id: str):

    return execute(
        get_service().get_safety,
        trekker_id
    )


@router.get("/groups")
def groups():

    return execute(
        get_service().get_groups
    )


@router.get("/trekkers/{trekker_id}/eta")
def eta(trekker_id: str):

    return execute(
        get_service().get_eta,
        trekker_id
    )


@router.get("/trekkers/{trekker_id}/movement")
def movement(trekker_id: str):

    return execute(
        get_service().get_movement,
        trekker_id
    )


@router.get("/trekkers/{trekker_id}/fatigue")
def fatigue(trekker_id: str):

    return execute(
        get_service().get_fatigue,
        trekker_id
    )


@router.get("/trekkers/{trekker_id}/separation")
def separation(trekker_id: str):

    return execute(
        get_service().get_separation,
        trekker_id
    )
