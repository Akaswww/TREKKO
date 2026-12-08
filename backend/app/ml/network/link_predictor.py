"""Planned module: link_predictor. Not implemented yet."""

from pathlib import Path

import joblib
import pandas as pd


ROOT = Path(__file__).resolve().parents[4]

MODEL_PATH = ROOT / "models/network/link_predictor.joblib"


class LinkPredictor:

    def __init__(self):

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Train the link prediction model first."
            )

        self.model = joblib.load(MODEL_PATH)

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

        if distance_m < 0:
            raise ValueError("Invalid distance")

        if terrain not in {"open", "forest", "ridge"}:
            raise ValueError("Invalid terrain")

        if not 0 <= battery_percent <= 100:
            raise ValueError("Invalid battery percentage")

        if not 0 <= recent_delivery_ratio <= 1:
            raise ValueError("Invalid delivery ratio")

        if history_count < 0:
            raise ValueError("Invalid history count")

        features = pd.DataFrame([{
            "distance_m": distance_m,
            "terrain": terrain,
            "relative_speed_mps": relative_speed_mps,
            "battery_percent": battery_percent,
            "previous_rssi_dbm": previous_rssi_dbm,
            "previous_snr_db": previous_snr_db,
            "recent_delivery_ratio": recent_delivery_ratio,
            "history_count": history_count
        }])

        probability = float(
            self.model.predict_proba(features)[0][1]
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
            "model_source": "synthetic"
        }
