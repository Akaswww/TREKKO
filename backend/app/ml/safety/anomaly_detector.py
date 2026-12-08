
from pathlib import Path

import joblib
import pandas as pd
import numpy as np

from .movement_features import FEATURES


ROOT = Path(__file__).resolve().parents[4]

MODEL_PATH = (
    ROOT / "models/safety/movement_anomaly.joblib"
)


class MovementAnomalyDetector:

    def __init__(self):
        self.model = joblib.load(MODEL_PATH)

    def predict(self, **features):

        missing = [
            name for name in FEATURES
            if name not in features
        ]

        if missing:
            raise ValueError(f"Missing features: {missing}")

        df = pd.DataFrame([features])[FEATURES]

        if not np.isfinite(df.to_numpy(dtype=float)).all():
            raise ValueError("Invalid movement features")

        prediction = int(self.model.predict(df)[0])

        score = float(
            -self.model.decision_function(df)[0]
        )

        ml_anomaly = prediction == -1

        speed = features["speed_mps"]
        rest = features["rest_duration_s"]
        heading = features["heading_change_deg"]

        reasons = []

        if rest >= 1800:
            reasons.append("PROLONGED_INACTIVITY")

        if speed >= 0.3 and heading >= 120:
            reasons.append("LARGE_DIRECTION_CHANGE")

        if speed > 3.5:
            reasons.append("UNUSUALLY_FAST_MOVEMENT")

        if (
            features["speed_change_mps"] <= -0.8
            and speed > 0.05
        ):
            reasons.append("SUDDEN_SLOWDOWN")

        normal_rest = (
            speed <= 0.05
            and 0 < rest <= 600
        )

        if reasons:
            unusual = True

        elif normal_rest:
            unusual = False

        else:
            unusual = ml_anomaly

        if unusual and not reasons:
            reasons.append("ML_DETECTED_ANOMALY")

        if unusual:
            status = "REVIEW_MOVEMENT"

        elif normal_rest:
            status = "RESTING"

        else:
            status = "NORMAL"

        return {
            "is_anomaly": unusual,
            "ml_anomaly": ml_anomaly,
            "anomaly_score": round(score, 4),
            "status": status,
            "reasons": reasons,
            "recommended_action": (
                "Check trekker status"
                if unusual else "Continue monitoring"
            ),
            "detection_method": "hybrid",
            "advisory_only": True
        }
