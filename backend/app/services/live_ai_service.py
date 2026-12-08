from app.services.live_predictions import (
    LivePredictionEngine
)

from app.services.live_data_provider import (
    LiveDataProvider
)

from app.ml.navigation.route_deviation import (
    RouteDeviationDetector
)

from app.ml.safety.dynamic_groups import (
    DynamicGroupFormation
)

from app.ml.safety.smart_checkin import (
    SmartCheckIn
)


class LiveAIService:

    def __init__(self, session_id="LIVE-001"):

        self.provider = LiveDataProvider(
            session_id
        )

        self.groups = DynamicGroupFormation()

        self.checkin = SmartCheckIn()

        route = self.provider.get_route()

        coordinates = [
            (p["latitude"], p["longitude"])
            for p in route["coordinates"]
        ]

        self.route_detector = (
            RouteDeviationDetector(coordinates) 
        )
        self.predictions = LivePredictionEngine(
            self.provider,
            self.route_detector
        )
    def get_eta(self, trekker_id):
    
        return self.predictions.get_eta(
            trekker_id
        )
    
    
    def get_movement(self, trekker_id):
    
        return self.predictions.get_movement(
            trekker_id
        )
    
    
    def get_fatigue(self, trekker_id):
    
        return self.predictions.get_fatigue(
            trekker_id
        )
    
    
    def get_separation(self, trekker_id):
    
        return self.predictions.get_separation(
            trekker_id
        )
    
    def get_location(self, trekker_id):

        row = self.provider.get_latest(
            trekker_id
        )

        result = row.to_dict()

        result["update_age_s"] = round(
            max(
                0,
                self.provider.current_time
                - row["timestamp"]
            ),
            2
        )

        return result

    def get_trekkers(self):

        df = self.provider.get_group_observations()

        members = self.provider.get_members()

        latest = (
            df.sort_values("timestamp")
            .drop_duplicates(
                "trekker_id",
                keep="last"
            )
        )

        now = self.provider.current_time

        results = []

        for _, row in latest.iterrows():

            record = row.to_dict()

            record["update_age_s"] = round(
                max(0, now - row["timestamp"]),
                2
            )

            record["location_status"] = (
                "FRESH"
                if record["update_age_s"] < 90
                else "STALE"
            )

            results.append(record)

        observed = set(
            latest["trekker_id"].tolist()
        )

        return {
            "session_id": self.provider.session_id,
            "registered_devices": len(members),
            "observed_devices": len(results),
            "never_seen_devices": sorted(
                set(members) - observed
            ),
            "trekkers": results
        }

    def get_groups(self):

        df = self.provider.get_group_observations()

        result = self.groups.detect(
            df,
            current_time=self.provider.current_time
        )

        observed = set(df["trekker_id"])

        result["never_seen_devices"] = sorted(
            set(self.provider.get_members())
            - observed
        )

        return result

    def get_route_deviation(self, trekker_id):

        location = self.get_location(trekker_id)

        if location["update_age_s"] >= 90:

            return {
                "status": "STALE_LOCATION",
                "deviation_m": None,
                "update_age_s": location["update_age_s"]
            }

        result = self.route_detector.detect(
            location["latitude"],
            location["longitude"]
        )

        return {
            "trekker_id": trekker_id,
            "data_source": location["data_source"],
            **result
        }

    
        
    def get_safety(self, trekker_id):
    
        location = self.get_location(trekker_id)
    
        deviation = self.get_route_deviation(
            trekker_id
        )
    
        movement = self.get_movement(trekker_id)
    
        fatigue = self.get_fatigue(trekker_id)
    
        separation = self.get_separation(trekker_id)
    
        not_evaluated = [
            "network_failure",
            "manual_sos"
        ]
    
        if "is_anomaly" not in movement:
            not_evaluated.append("movement_anomaly")
    
        if fatigue.get("status") != "ESTIMATED":
            not_evaluated.append("fatigue")
    
        if "predicted_distance_m" not in separation:
            not_evaluated.append("group_separation")
    
        if deviation.get("deviation_m") is None:
            not_evaluated.append("route_deviation")
    
        decision = self.checkin.evaluate(
            seconds_since_last_update=(
                location["update_age_s"]
            ),
            route_status=deviation["status"],
            group_status=separation.get(
                "status", "UNKNOWN"
            ),
            movement_anomaly=movement.get(
                "is_anomaly", False
            ),
            fatigue_score=fatigue.get(
                "fatigue_score"
            )
        )
    
        return {
            "trekker_id": trekker_id,
            "location": location,
            "route_deviation": deviation,
            "movement": movement,
            "fatigue": fatigue,
            "group_separation": separation,
            "safety_decision": decision,
            "checks_not_evaluated": not_evaluated,
            "assessment_complete": not not_evaluated,
            "data_source": location["data_source"],
            "advisory_only": True
        }
    
    