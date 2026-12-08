
import numpy as np


class FatigueEstimator:

    def estimate(self, observations):

        df = observations.sort_values(
            "timestamp"
        ).copy()

        if len(df) < 60:
            return {
                "status": "INSUFFICIENT_HISTORY",
                "fatigue_score": None
            }

        df["adjusted_speed"] = (
            df["speed_mps"]
            * np.exp(
                0.025 * df["slope_deg"].clip(lower=0)
            )
        )

        # First 20 minutes of observations.
        baseline = df[
            df["timestamp"]
            <= df["timestamp"].iloc[0] + 1200
        ]

        # Latest 15 minutes.
        recent = df[
            df["timestamp"]
            >= df["timestamp"].iloc[-1] - 900
        ]

        baseline_moving = baseline[
            baseline["speed_mps"] > 0.2
        ]

        recent_moving = recent[
            recent["speed_mps"] > 0.2
        ]

        if (
            len(baseline_moving) < 10
            or len(recent_moving) < 5
        ):
            return {
                "status": "INSUFFICIENT_MOVEMENT",
                "fatigue_score": None
            }

        baseline_speed = float(
            baseline_moving["adjusted_speed"].median()
        )

        recent_speed = float(
            recent_moving["adjusted_speed"].median()
        )

        pace_reduction = np.clip(
            1 - recent_speed / baseline_speed,
            0, 1
        )

        baseline_rest = float(
            baseline["is_resting"].mean()
        )

        recent_rest = float(
            recent["is_resting"].mean()
        )

        rest_increase = np.clip(
            recent_rest - baseline_rest,
            0, 1
        )

        elapsed_hours = (
            df["timestamp"].iloc[-1]
            - df["timestamp"].iloc[0]
        ) / 3600

        elevation_gain = max(
            0,
            float(
                df["elevation_gain_m"].iloc[-1]
                - df["elevation_gain_m"].iloc[0]
            )
        )

        duration_factor = min(
            elapsed_hours / 8, 1
        )

        elevation_factor = min(
            elevation_gain / 2000, 1
        )

        score = (
            60 * pace_reduction
            + 20 * rest_increase
            + 10 * duration_factor
            + 10 * elevation_factor
        )

        score = float(np.clip(score, 0, 100))

        if score < 20:
            level = "LOW"

        elif score < 40:
            level = "MODERATE"

        else:
            level = "ELEVATED"

        return {
            "status": "ESTIMATED",
            "fatigue_score": round(score, 2),
            "indicator_level": level,
            "baseline_speed_mps": round(
                baseline_speed, 3
            ),
            "recent_speed_mps": round(
                recent_speed, 3
            ),
            "pace_reduction_percent": round(
                pace_reduction * 100, 2
            ),
            "recent_rest_percent": round(
                recent_rest * 100, 2
            ),
            "elapsed_hours": round(
                elapsed_hours, 2
            ),
            "elevation_gain_m": round(
                elevation_gain, 2
            ),
            "method": "heuristic_movement_analysis",
            "advisory_only": True
        }
