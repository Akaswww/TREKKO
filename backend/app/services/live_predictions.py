
import numpy as np

from app.services.live_features import (
    LiveFeatureEngineer
)

from app.ml.navigation.eta_predictor import (
    ETAPredictor
)

from app.ml.navigation.eta_features import (
    prepare_eta_features,
    FEATURES as ETA_FEATURES
)

from app.ml.safety.movement_features import (
    prepare_movement_features,
    FEATURES as MOVEMENT_FEATURES
)

from app.ml.safety.anomaly_detector import (
    MovementAnomalyDetector
)

from app.ml.safety.fatigue_estimator import (
    FatigueEstimator
)

from app.ml.safety.group_separation import (
    GroupSeparationPredictor
)


class LivePredictionEngine:

    def __init__(
        self,
        provider,
        route_detector
    ):

        self.provider = provider
        self.route_detector = route_detector

        self.feature_engineer = LiveFeatureEngineer(
            route_detector,
            provider.get_route()
        )

        self.eta = ETAPredictor()

        self.anomaly = MovementAnomalyDetector()

        self.fatigue = FatigueEstimator()

        self.separation = GroupSeparationPredictor()

    def unavailable(self, status):

        return {
            "status": status,
            "advisory_only": True
        }

    def prepare_history(self, trekker_id):

        history = self.provider.get_history(
            trekker_id
        )

        history = (
            history.sort_values("timestamp")
            .drop_duplicates("timestamp", keep="last")
        )

        age = (
            self.provider.current_time
            - history["timestamp"].iloc[-1]
        )

        if age >= 90 or age < 0:

            return None, "STALE_OR_INVALID_LOCATION"

        if len(history) < 2:

            return None, "INSUFFICIENT_HISTORY"

        try:

            features = self.feature_engineer.prepare(
                history
            )

        except ValueError:

            return None, "INVALID_GPS_HISTORY"

        if features["history_gap"].any():

            return None, "INCOMPLETE_GPS_HISTORY"

        return features, None

    def get_eta(self, trekker_id):

        history, error = self.prepare_history(
            trekker_id
        )

        if error:
            return self.unavailable(error)

        if len(history) < 5:

            return self.unavailable(
                "INSUFFICIENT_HISTORY"
            )

        latest = history.iloc[-1]

        deviation = self.route_detector.detect(
            latest["latitude"],
            latest["longitude"]
        )

        if deviation["status"] != "ON_TRAIL":

            return self.unavailable(
                "ROUTE_REVIEW_REQUIRED"
            )

        # Match the timestamp used during training.
        history["timestamp"] = (
            history["elapsed_time_s"]
        )

        history = prepare_eta_features(history)

        row = history.iloc[-1]

        features = {
            name: float(row[name])
            for name in ETA_FEATURES
        }

        if not np.isfinite(
            list(features.values())
        ).all():

            return self.unavailable(
                "INVALID_MODEL_FEATURES"
            )

        result = self.eta.predict(**features)

        return {
            "status": "ESTIMATED",
            "trekker_id": trekker_id,
            "remaining_distance_km": round(
                features["remaining_distance_m"] / 1000,
                3
            ),
            "average_speed_mps": round(
                features["average_speed_mps"], 3
            ),
            "recent_speed_mps": round(
                features["recent_speed_mps"], 3
            ),
            "history_count": len(history),
            **result,
            "input_source": row["data_source"],
            "advisory_only": True
        }

    def get_movement(self, trekker_id):

        history, error = self.prepare_history(
            trekker_id
        )

        if error:
            return self.unavailable(error)

        if len(history) < 10:

            return self.unavailable(
                "INSUFFICIENT_HISTORY"
            )

        history = prepare_movement_features(
            history
        )

        row = history.iloc[-1]

        features = {
            name: float(row[name])
            for name in MOVEMENT_FEATURES
        }

        if not np.isfinite(
            list(features.values())
        ).all():

            return self.unavailable(
                "INVALID_MODEL_FEATURES"
            )

        result = self.anomaly.predict(
            **features
        )

        return {
            "trekker_id": trekker_id,
            "history_count": len(history),
            "data_source": row["data_source"],
            **result
        }

    def get_fatigue(self, trekker_id):

        history, error = self.prepare_history(
            trekker_id
        )

        if error:
            return self.unavailable(error)

        if (
            len(history) < 60
            or history["elapsed_time_s"].iloc[-1] < 2100
        ):

            return self.unavailable(
                "INSUFFICIENT_HISTORY"
            )

        result = self.fatigue.estimate(
            history
        )

        return {
            "trekker_id": trekker_id,
            "history_count": len(history),
            "data_source": history["data_source"].iloc[-1],
            **result
        }

    def get_separation(self, trekker_id):

        observations = (
            self.provider.get_group_observations()
        )

        if observations.empty:

            return self.unavailable(
                "INSUFFICIENT_HISTORY"
            )

        now = self.provider.current_time

        recent = observations[
            observations["timestamp"].between(
                now - 390,
                now
            )
        ].copy()

        latest = (
            recent.sort_values("timestamp")
            .drop_duplicates(
                "trekker_id",
                keep="last"
            )
        )

        fresh = latest[
            latest["timestamp"] >= now - 90
        ]

        if trekker_id not in fresh["trekker_id"].values:

            return self.unavailable(
                "STALE_OR_INVALID_LOCATION"
            )

        recent = recent[
            recent["trekker_id"].isin(
                fresh["trekker_id"]
            )
        ]

        return self.separation.predict(
            recent,
            trekker_id
        )
