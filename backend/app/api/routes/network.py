
from functools import lru_cache
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.ml.network.link_predictor import LinkPredictor

from app.core.serialization import make_serializable


router = APIRouter(tags=["Network AI"])


class LinkRequest(BaseModel):

    distance_m: float = Field(ge=0)

    terrain: Literal["open", "forest", "ridge"]

    relative_speed_mps: float = Field(ge=0)

    battery_percent: float = Field(ge=0, le=100)

    previous_rssi_dbm: float

    previous_snr_db: float

    recent_delivery_ratio: float = Field(ge=0, le=1)

    history_count: int = Field(ge=0, le=20)


@lru_cache(maxsize=1)
def get_link_predictor():

    return LinkPredictor()


@router.post("/network/predict")
def predict_link(request: LinkRequest):

    result = get_link_predictor().predict(
        **request.model_dump()
    )

    return make_serializable(result)


@lru_cache(maxsize=1)
def get_federated_predictor():

    from app.federated.predictor import (
        FederatedLinkPredictor
    )

    return FederatedLinkPredictor()


@router.post("/network/federated/predict")
def predict_federated_link(request: LinkRequest):

    result = get_federated_predictor().predict(
        **request.model_dump()
    )

    return make_serializable(result)
