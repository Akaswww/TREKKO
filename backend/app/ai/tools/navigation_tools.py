
from app.ml.navigation.eta_predictor import ETAPredictor

from app.ml.navigation.eta_features import (
    prepare_eta_features,
    FEATURES
)


class NavigationTools:

    def __init__(self, provider):

        self.provider = provider
        self.eta_predictor = ETAPredictor()

    def get_location(self, trekker_id):

        row = self.provider.get_latest(trekker_id)

        return {
            "trekker_id": trekker_id,
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"]),
            "altitude_m": float(row["altitude_m"]),
            "speed_mps": float(row["speed_mps"]),
            "timestamp": int(row["timestamp"]),
            "update_age_s": int(
                self.provider.current_time
                - row["timestamp"]
            ),
            "data_source": "synthetic"
        }

    def get_eta(self, trekker_id):

        history = self.provider.get_history(
            trekker_id
        )

        history = prepare_eta_features(history)

        row = history.iloc[-1]

        features = {
            name: row[name]
            for name in FEATURES
        }

        result = self.eta_predictor.predict(
            **features
        )

        return {
            "trekker_id": trekker_id,
            "remaining_distance_km": round(
                float(row["remaining_distance_m"]) / 1000,
                2
            ),
            "observation_age_s": int(
                self.provider.current_time
                - row["timestamp"]
            ),
            **result
        }
