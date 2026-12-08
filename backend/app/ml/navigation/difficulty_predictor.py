"""Planned module: difficulty_predictor. Not implemented yet."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[4]

MODEL_PATH = (
    ROOT / "models/navigation/difficulty_predictor.joblib"
)


class DifficultyPredictor:

    def __init__(self):

        self.model = joblib.load(MODEL_PATH)

    def predict(self, **features):

        required = list(
            self.model.feature_names_in_
        )

        missing = [
            name for name in required
            if name not in features
        ]

        if missing:
            raise ValueError(
                f"Missing features: {missing}"
            )

        df = pd.DataFrame([features])[required]

        if not np.isfinite(
            df.to_numpy(dtype=float)
        ).all():
            raise ValueError("Invalid numerical input")

        for name in [
            "terrain_difficulty",
            "experience_level",
            "fitness_level"
        ]:
            if not 1 <= features[name] <= 5:
                raise ValueError(
                    f"{name} must be between 1 and 5"
                )

        score = float(
            self.model.predict(df)[0]
        )

        score = float(
            np.clip(score, 0, 100)
        )

        if score < 25:
            level = "EASY"

        elif score < 50:
            level = "MODERATE"

        elif score < 75:
            level = "CHALLENGING"

        else:
            level = "VERY_CHALLENGING"

        return {
            "difficulty_score": round(score, 2),
            "difficulty_level": level,
            "model_source": "synthetic_rule_based",
            "advisory_only": True
        }
