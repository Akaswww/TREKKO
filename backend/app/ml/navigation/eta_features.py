
import numpy as np


FEATURES = [
    "remaining_distance_m",
    "distance_covered_m",
    "altitude_m",
    "speed_mps",
    "average_speed_mps",
    "recent_speed_mps",
    "elevation_gain_m",
    "slope_deg",
    "rest_duration_s",
    "is_resting",
    "timestamp"
]

TARGET = "remaining_time_s"


def prepare_eta_features(df):

    df = df.sort_values([
        "session_id",
        "trekker_id",
        "timestamp"
    ]).copy()

    groups = df.groupby([
        "session_id",
        "trekker_id"
    ])

    # Average progress speed since the trek began.
    df["average_speed_mps"] = np.where(
        df["timestamp"] > 0,
        df["distance_covered_m"]
        / df["timestamp"].clip(lower=1),
        df["speed_mps"]
    )

    # Average speed over the latest 10 observations.
    df["recent_speed_mps"] = groups[
        "speed_mps"
    ].transform(
        lambda x: x.rolling(
            window=10,
            min_periods=1
        ).mean()
    )

    return df
