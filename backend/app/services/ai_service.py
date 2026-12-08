
from functools import lru_cache

from app.ai.tools.data_provider import TrekkoDataProvider
from app.ai.tools.navigation_tools import NavigationTools
from app.ai.tools.safety_tools import SafetyTools

from app.ml.safety.smart_checkin import SmartCheckIn


class AIService:

    def __init__(self):

        self.provider = TrekkoDataProvider()

        self.navigation = NavigationTools(
            self.provider
        )

        self.safety = SafetyTools(
            self.provider
        )

        self.checkin = SmartCheckIn()

    def get_trekkers(self):

        observations = (
            self.provider.get_group_observations()
        )

        trekker_ids = sorted(
            observations["trekker_id"].unique()
        )

        return {
            "total_trekkers": len(trekker_ids),
            "data_source": "synthetic",
            "simulation_time": self.provider.current_time,
            "trekkers": [
                self.navigation.get_location(trekker_id)
                for trekker_id in trekker_ids
            ]
        }

    def get_location(self, trekker_id):

        return self.navigation.get_location(
            trekker_id
        )

    def get_eta(self, trekker_id):

        return self.navigation.get_eta(
            trekker_id
        )

    def get_fatigue(self, trekker_id):

        return self.safety.get_fatigue(
            trekker_id
        )

    def get_movement(self, trekker_id):

        return self.safety.get_movement(
            trekker_id
        )

    def get_groups(self):

        return self.safety.get_groups()

    def get_separation(self, trekker_id):

        return self.safety.get_separation(
            trekker_id
        )

    def get_safety_status(self, trekker_id):

        location = self.get_location(trekker_id)

        movement = self.get_movement(trekker_id)

        fatigue = self.get_fatigue(trekker_id)

        separation = self.get_separation(trekker_id)

        decision = self.checkin.evaluate(
            seconds_since_last_update=(
                location["update_age_s"]
            ),
            group_status=separation.get(
                "status", "INSUFFICIENT_HISTORY"
            ),
            movement_anomaly=movement["is_anomaly"],
            fatigue_score=fatigue.get("fatigue_score")
        )

        return {
            "trekker_id": trekker_id,
            "location": location,
            "movement": movement,
            "fatigue": fatigue,
            "group_separation": separation,
            "safety_decision": decision,
            "checks_not_evaluated": [
                "route_deviation",
                "network_failure",
                "manual_sos"
            ],
            "data_source": "synthetic"
        }


@lru_cache(maxsize=1)
def get_ai_service():

    return AIService()


@lru_cache(maxsize=1)
def get_agent():

    from app.ai.agents.trekking_agent import (
        TrekkingAgent
    )

    return TrekkingAgent()
