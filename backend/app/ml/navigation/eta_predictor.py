"""Planned module: eta_predictor. Not implemented yet."""

from pathlib import Path

import joblib
import pandas as pd

from .eta_features import FEATURES


ROOT = Path(__file__).resolve().parents[4]

MODEL_PATH = (
    ROOT / "models/navigation/eta_predictor.joblib"
)


class ETAPredictor:

    def __init__(self):

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Train the ETA model first."
            )

        self.model = joblib.load(MODEL_PATH)

    def predict(self, **features):

        missing = [
            name for name in FEATURES
            if name not in features
        ]

        if missing:
            raise ValueError(
                f"Missing features: {missing}"
            )

        if features["remaining_distance_m"] < 0:
            raise ValueError("Invalid remaining distance")

        if features["remaining_distance_m"] == 0:

            seconds = 0

        else:

            df = pd.DataFrame(
                [features]
            )[FEATURES]

            seconds = max(
                0,
                float(self.model.predict(df)[0])
            )

        total_minutes = round(seconds / 60)

        hours, minutes = divmod(
            total_minutes, 60
        )

        return {
            "remaining_time_seconds": round(seconds, 2),
            "remaining_time_minutes": round(seconds / 60, 2),
            "remaining_time_hours": round(seconds / 3600, 2),
            "formatted_eta": f"{hours}h {minutes}m",
            "model_source": "synthetic"
        }
