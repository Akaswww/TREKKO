
from app.ml.safety.fatigue_estimator import (
    FatigueEstimator
)

from app.ml.safety.dynamic_groups import (
    DynamicGroupFormation
)

from app.ml.safety.group_separation import (
    GroupSeparationPredictor
)

from app.ml.safety.anomaly_detector import (
    MovementAnomalyDetector
)

from app.ml.safety.movement_features import (
    prepare_movement_features,
    FEATURES
)


class SafetyTools:

    def __init__(self, provider):

        self.provider = provider

        self.fatigue = FatigueEstimator()
        self.groups = DynamicGroupFormation()
        self.separation = GroupSeparationPredictor()
        self.anomaly = MovementAnomalyDetector()

    def get_fatigue(self, trekker_id):

        history = self.provider.get_history(
            trekker_id
        )

        return self.fatigue.estimate(history)

    def get_groups(self):

        observations = (
            self.provider.get_group_observations()
        )

        return self.groups.detect(
            observations,
            current_time=self.provider.current_time
        )

    def get_separation(self, trekker_id):

        observations = (
            self.provider.get_group_observations()
        )

        return self.separation.predict(
            observations,
            trekker_id
        )

    def get_movement(self, trekker_id):

        history = self.provider.get_history(
            trekker_id
        )

        history = prepare_movement_features(
            history
        )

        row = history.iloc[-1]

        features = {
            name: row[name]
            for name in FEATURES
        }

        return self.anomaly.predict(**features)
