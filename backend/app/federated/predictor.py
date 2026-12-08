
from pathlib import Path

import torch
import pandas as pd

from .model import TrekkoLinkModel
from .data_partition import encode_features


ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = (
    ROOT / "models/federated/federated_global_model.pt"
)


class FederatedLinkPredictor:

    def __init__(self):

        if not MODEL_PATH.exists():

            raise FileNotFoundError(
                "Train the federated model first."
            )

        self.model = TrekkoLinkModel(
            input_size=10
        )

        self.model.load_state_dict(
            torch.load(
                MODEL_PATH,
                map_location="cpu",
                weights_only=True
            )
        )

        self.model.eval()

    def predict(
        self,
        distance_m,
        terrain,
        relative_speed_mps,
        battery_percent,
        previous_rssi_dbm,
        previous_snr_db,
        recent_delivery_ratio,
        history_count
    ):

        if terrain not in {
            "open", "forest", "ridge"
        }:
            raise ValueError("Invalid terrain")

        if distance_m < 0:
            raise ValueError("Invalid distance")

        if not 0 <= battery_percent <= 100:
            raise ValueError("Invalid battery")

        if not 0 <= recent_delivery_ratio <= 1:
            raise ValueError("Invalid delivery ratio")

        if not 0 <= history_count <= 20:
            raise ValueError("Invalid history count")

        df = pd.DataFrame([{
            "distance_m": distance_m,
            "terrain": terrain,
            "relative_speed_mps": relative_speed_mps,
            "battery_percent": battery_percent,
            "previous_rssi_dbm": previous_rssi_dbm,
            "previous_snr_db": previous_snr_db,
            "recent_delivery_ratio": recent_delivery_ratio,
            "history_count": history_count,

            # Placeholder required by the existing
            # encoder. Not used as an input feature.
            "acknowledged_delivery": 0
        }])

        X, _ = encode_features(df)

        tensor = torch.tensor(
            X, dtype=torch.float32
        )

        with torch.no_grad():

            probability = (
                self.model
                .predict_probability(tensor)
                .item()
            )

        if probability >= 0.75:
            quality = "HIGH"

        elif probability >= 0.40:
            quality = "MODERATE"

        else:
            quality = "LOW"

        return {
            "delivery_probability": probability,
            "delivery_percentage": round(
                probability * 100, 2
            ),
            "link_quality": quality,
            "model_source": "federated_synthetic",
            "algorithm": "FedAvg Neural Network"
        }
