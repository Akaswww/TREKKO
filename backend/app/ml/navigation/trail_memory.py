"""Planned module: trail_memory. Not implemented yet."""

import numpy as np
import pandas as pd

from sklearn.cluster import DBSCAN


class TrailMemory:

    EARTH_RADIUS_M = 6371000

    def __init__(
        self,
        radius_m=50,
        min_samples=5,
        min_visitors=3
    ):

        self.radius_m = radius_m
        self.min_samples = min_samples
        self.min_visitors = min_visitors

    def extract_rest_events(self, df):

        df = df.sort_values([
            "session_id",
            "trekker_id",
            "timestamp"
        ])

        events = []

        for (session, trekker), group in df.groupby(
            ["session_id", "trekker_id"]
        ):

            group = group.copy()

            # Exclude final destination observations.
            group["resting"] = (
                (group["is_resting"] == 1)
                & (group["remaining_distance_m"] > 0)
            )

            group["event_id"] = (
                group["resting"]
                .ne(group["resting"].shift())
                .cumsum()
            )

            resting = group[group["resting"]]

            for _, event in resting.groupby("event_id"):

                duration = event["rest_duration_s"].max()

                if duration < 60:
                    continue

                events.append({
                    "session_id": session,
                    "trekker_id": trekker,
                    "latitude": event["latitude"].mean(),
                    "longitude": event["longitude"].mean(),
                    "altitude_m": event["altitude_m"].mean(),
                    "rest_duration_s": duration,
                    "distance_covered_m": (
                        event["distance_covered_m"].mean()
                    )
                })

        return pd.DataFrame(events)

    def discover_rest_points(self, df):

        events = self.extract_rest_events(df)

        if events.empty:
            return pd.DataFrame(), events

        coordinates = np.radians(
            events[["latitude", "longitude"]]
            .to_numpy()
        )

        clustering = DBSCAN(
            eps=self.radius_m / self.EARTH_RADIUS_M,
            min_samples=self.min_samples,
            metric="haversine",
            algorithm="ball_tree"
        )

        events["cluster_id"] = (
            clustering.fit_predict(coordinates)
        )

        clusters = []

        for cluster_id, group in events.groupby(
            "cluster_id"
        ):

            if cluster_id == -1:
                continue

            visitors = group[
                ["session_id", "trekker_id"]
            ].drop_duplicates().shape[0]

            if visitors < self.min_visitors:
                continue

            clusters.append({
                "rest_point_id": f"REST-{cluster_id:03d}",
                "cluster_id": int(cluster_id),
                "latitude": group["latitude"].mean(),
                "longitude": group["longitude"].mean(),
                "altitude_m": round(
                    group["altitude_m"].mean(), 2
                ),
                "historical_visits": visitors,
                "rest_events": len(group),
                "average_rest_minutes": round(
                    group["rest_duration_s"].mean() / 60,
                    2
                ),
                "data_source": "synthetic"
            })

        return pd.DataFrame(clusters), events
