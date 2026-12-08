
import numpy as np
import pandas as pd

from pyproj import Geod


class LiveFeatureEngineer:

    def __init__(self, route_detector, route):

        self.route_detector = route_detector
        self.route = route

        self.geod = Geod(ellps="WGS84")

        self.total_distance_m = float(
            route["coordinates"][-1]["distance_covered_m"]
        )

    def prepare(self, observations):

        df = (
            observations
            .sort_values("timestamp")
            .drop_duplicates("timestamp", keep="last")
            .reset_index(drop=True)
            .copy()
        )

        if len(df) < 2:
            raise ValueError("Insufficient GPS history")

        required = [
            "latitude",
            "longitude",
            "altitude_m",
            "speed_mps",
            "heading_deg",
            "timestamp"
        ]

        if df[required].isnull().any().any():
            raise ValueError("Incomplete GPS observations")

        if not np.isfinite(
            df[required].to_numpy(dtype=float)
        ).all():
            raise ValueError("Invalid GPS observations")

        distances = [0.0]
        route_progress = []

        for i in range(len(df)):

            row = df.iloc[i]

            result = self.route_detector.detect(
                row["latitude"],
                row["longitude"]
            )

            route_progress.append(
                result["estimated_route_progress_percent"]
            )

            if i == 0:
                continue

            previous = df.iloc[i - 1]

            _, _, distance = self.geod.inv(
                previous["longitude"],
                previous["latitude"],
                row["longitude"],
                row["latitude"]
            )

            distances.append(distance)

        df["segment_distance_m"] = distances

        df["elapsed_time_s"] = (
            df["timestamp"] - df["timestamp"].iloc[0]
        )

        df["time_difference_s"] = (
            df["timestamp"].diff().fillna(0)
        )

        df["history_gap"] = (
            df["time_difference_s"] > 90
        )

        df["distance_covered_m"] = (
            np.array(route_progress)
            / 100
            * self.total_distance_m
        )

        df["remaining_distance_m"] = np.maximum(
            0,
            self.total_distance_m
            - df["distance_covered_m"]
        )

        elevation_change = (
            df["altitude_m"].diff().fillna(0)
        )

        # Do not assume movement during missing updates.
        valid_segment = ~df["history_gap"]

        df["elevation_gain_m"] = (
            elevation_change
            .clip(lower=0)
            .where(valid_segment, 0)
            .cumsum()
        )

        df["slope_deg"] = np.degrees(
            np.arctan2(
                elevation_change,
                df["segment_distance_m"].clip(lower=5)
            )
        ).clip(-45, 45)

        df.loc[
            df["history_gap"], "slope_deg"
        ] = np.nan

        df["is_resting"] = (
            df["speed_mps"] <= 0.05
        ).astype(int)

        rest_duration = []
        duration = 0.0

        for i in range(len(df)):

            if (
                i > 0
                and df.loc[i, "is_resting"] == 1
                and df.loc[i - 1, "is_resting"] == 1
                and not df.loc[i, "history_gap"]
            ):

                duration += float(
                    df.loc[i, "time_difference_s"]
                )

            else:
                duration = 0.0

            rest_duration.append(duration)

        df["rest_duration_s"] = rest_duration

        return df
