"""Planned module: group_separation. Not implemented yet."""

import numpy as np
import pandas as pd

from sklearn.linear_model import LinearRegression
from pyproj import Geod


class GroupSeparationPredictor:

    def __init__(
        self,
        warning_distance=100,
        high_distance=250,
        forecast_seconds=300
    ):

        self.warning_distance = warning_distance
        self.high_distance = high_distance
        self.forecast_seconds = forecast_seconds

        self.geod = Geod(ellps="WGS84")

    def calculate_distance(
        self, lat1, lon1, lat2, lon2
    ):

        _, _, distance = self.geod.inv(
            lon1, lat1,
            lon2, lat2
        )

        return float(distance)

    def predict(self, observations, trekker_id):

        df = observations.sort_values(
            "timestamp"
        ).copy()

        if df["session_id"].nunique() != 1:
            raise ValueError(
                "Provide observations from one session"
            )

        history = []

        for timestamp, group in df.groupby("timestamp"):

            target = group[
                group["trekker_id"] == trekker_id
            ]

            others = group[
                group["trekker_id"] != trekker_id
            ]

            if len(target) != 1 or len(others) < 2:
                continue

            target = target.iloc[0]

            group_lat = others["latitude"].median()
            group_lon = others["longitude"].median()

            distance = self.calculate_distance(
                target["latitude"],
                target["longitude"],
                group_lat,
                group_lon
            )

            history.append({
                "timestamp": timestamp,
                "distance_m": distance
            })

        history = pd.DataFrame(history)

        if len(history) < 5:

            return {
                "status": "INSUFFICIENT_HISTORY",
                "trekker_id": trekker_id
            }

        # Use only the latest five minutes.
        latest_time = history["timestamp"].iloc[-1]

        recent = history[
            history["timestamp"] >= latest_time - 300
        ].copy()

        if len(recent) < 5:

            return {
                "status": "INSUFFICIENT_HISTORY",
                "trekker_id": trekker_id
            }

        X = (
            recent["timestamp"]
            - recent["timestamp"].iloc[0]
        ).to_numpy().reshape(-1, 1)

        y = recent["distance_m"].to_numpy()

        model = LinearRegression()

        model.fit(X, y)

        current_distance = float(y[-1])

        separation_rate = float(model.coef_[0])

        predicted_distance = max(
            0,
            current_distance
            + separation_rate * self.forecast_seconds
        )

        risk_distance = max(
            current_distance,
            predicted_distance
        )

        if risk_distance >= self.high_distance:

            status = "HIGH_SEPARATION"

        elif risk_distance >= self.warning_distance:

            status = "SEPARATION_WARNING"

        else:

            status = "WITHIN_GROUP_RANGE"

        if separation_rate > 0.05:

            trend = "MOVING_APART"

        elif separation_rate < -0.05:

            trend = "GETTING_CLOSER"

        else:

            trend = "STABLE"

        return {
            "trekker_id": trekker_id,
            "current_distance_m": round(
                current_distance, 2
            ),
            "predicted_distance_m": round(
                predicted_distance, 2
            ),
            "separation_rate_mps": round(
                separation_rate, 3
            ),
            "forecast_minutes": (
                self.forecast_seconds / 60
            ),
            "movement_trend": trend,
            "status": status,
            "recommended_action": (
                "Check trekker and coordinate with group"
                if status != "WITHIN_GROUP_RANGE"
                else "Continue monitoring"
            ),
            "algorithm": "Linear Regression",
            "advisory_only": True
        }
