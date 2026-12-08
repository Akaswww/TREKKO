
import numpy as np
import pandas as pd

from sklearn.cluster import DBSCAN


class DynamicGroupFormation:

    EARTH_RADIUS_M = 6371000

    def __init__(
        self,
        radius_m=100,
        min_members=3,
        max_update_age_s=90
    ):

        self.radius_m = radius_m
        self.min_members = min_members
        self.max_update_age_s = max_update_age_s

    def detect(self, observations, current_time):

        df = observations.copy()

        # Keep only the latest observation per trekker.
        df = (
            df.sort_values("timestamp")
            .drop_duplicates(
                subset="trekker_id",
                keep="last"
            )
        )

        df["update_age_s"] = (
            current_time - df["timestamp"]
        )

        valid = (
            df["update_age_s"].between(
                0, self.max_update_age_s
            )
            & df["latitude"].between(-90, 90)
            & df["longitude"].between(-180, 180)
        )

        unavailable = df[~valid].copy()

        active = df[valid].copy()

        groups = []
        isolated = []

        if not active.empty:

            coordinates = np.radians(
                active[
                    ["latitude", "longitude"]
                ].to_numpy()
            )

            model = DBSCAN(
                eps=(
                    self.radius_m
                    / self.EARTH_RADIUS_M
                ),
                min_samples=self.min_members,
                metric="haversine",
                algorithm="ball_tree"
            )

            active["cluster_id"] = (
                model.fit_predict(coordinates)
            )

            for cluster_id, group in active.groupby(
                "cluster_id"
            ):

                if cluster_id == -1:

                    isolated.extend(
                        group["trekker_id"].tolist()
                    )

                    continue

                groups.append({
                    "group_id": f"GROUP-{cluster_id + 1:02d}",
                    "member_count": len(group),
                    "members": (
                        group["trekker_id"].tolist()
                    ),
                    "center_latitude": float(
                        group["latitude"].median()
                    ),
                    "center_longitude": float(
                        group["longitude"].median()
                    ),
                    "average_speed_mps": round(
                        float(group["speed_mps"].mean()),
                        3
                    )
                })

        return {
            "total_trekkers": len(df),
            "active_trekkers": len(active),
            "total_groups": len(groups),
            "groups": groups,
            "isolated_trekkers": isolated,
            "unavailable_trekkers": (
                unavailable["trekker_id"].tolist()
            ),
            "algorithm": "DBSCAN",
            "grouping_radius_m": self.radius_m,
            "advisory_only": True
        }
