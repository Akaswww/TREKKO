
import math


class SmartCheckIn:

    def evaluate(
        self,
        seconds_since_last_update,
        route_status="ON_TRAIL",
        group_status="WITHIN_GROUP_RANGE",
        movement_anomaly=False,
        fatigue_score=None,
        network_failure_probability=None,
        sos_active=False
    ):

        if (
            not math.isfinite(seconds_since_last_update)
            or seconds_since_last_update < 0
        ):
            raise ValueError("Invalid update age")

        if fatigue_score is not None:
            if not 0 <= fatigue_score <= 100:
                raise ValueError("Invalid fatigue score")

        if network_failure_probability is not None:
            if not 0 <= network_failure_probability <= 1:
                raise ValueError("Invalid probability")

        reasons = []
        severity = 0

        # Manual SOS always takes priority.
        if sos_active:
            return {
                "status": "SOS_ACTIVE",
                "priority": "CRITICAL",
                "notify_leader": True,
                "request_checkin": False,
                "reasons": ["MANUAL_SOS"],
                "action": "Process emergency request"
            }

        # Communication monitoring.
        if seconds_since_last_update >= 300:
            severity = max(severity, 3)
            reasons.append("COMMUNICATION_LOST")

        elif seconds_since_last_update >= 90:
            severity = max(severity, 2)
            reasons.append("STALE_LOCATION")

        elif seconds_since_last_update >= 60:
            severity = max(severity, 1)
            reasons.append("LOCATION_UPDATE_DELAYED")

        # Navigation monitoring.
        if route_status == "HIGH_DEVIATION":
            severity = max(severity, 3)
            reasons.append("HIGH_ROUTE_DEVIATION")

        elif route_status == "OFF_TRAIL":
            severity = max(severity, 2)
            reasons.append("OFF_TRAIL")

        elif route_status == "CAUTION":
            severity = max(severity, 1)
            reasons.append("ROUTE_CAUTION")

        # Group monitoring.
        if group_status == "HIGH_SEPARATION":
            severity = max(severity, 3)
            reasons.append("HIGH_GROUP_SEPARATION")

        elif group_status == "SEPARATION_WARNING":
            severity = max(severity, 2)
            reasons.append("GROUP_SEPARATION")

        # Movement monitoring.
        if movement_anomaly:
            severity = max(severity, 2)
            reasons.append("UNUSUAL_MOVEMENT")

        # Fatigue-related movement indicator.
        if fatigue_score is not None:
            if fatigue_score >= 40:
                severity = max(severity, 2)
                reasons.append("ELEVATED_FATIGUE_INDICATOR")

        # Predicted communication deterioration.
        if network_failure_probability is not None:
            if network_failure_probability >= 0.75:
                severity = max(severity, 1)
                reasons.append("NETWORK_FAILURE_RISK")

        statuses = {
            0: "NORMAL",
            1: "MONITOR",
            2: "CHECK_IN_REQUIRED",
            3: "LEADER_ATTENTION_REQUIRED"
        }

        priorities = {
            0: "NORMAL",
            1: "LOW",
            2: "MEDIUM",
            3: "HIGH"
        }

        actions = {
            0: "Continue monitoring",
            1: "Monitor upcoming updates",
            2: "Request trekker status confirmation",
            3: "Notify leader and verify trekker status"
        }

        return {
            "status": statuses[severity],
            "priority": priorities[severity],
            "request_checkin": severity >= 2,
            "notify_leader": severity >= 3,
            "reasons": reasons,
            "action": actions[severity],
            "seconds_since_last_update": (
                seconds_since_last_update
            ),
            "location_is_stale": (
                seconds_since_last_update >= 90
            ),
            "method": "hybrid_safety_decision_engine",
            "advisory_only": True
        }
