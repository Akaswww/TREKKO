
import numpy as np


FEATURES = [
    "speed_mps",
    "recent_speed_mps",
    "speed_change_mps",
    "speed_variability",
    "heading_change_deg",
    "rest_duration_s",
    "slope_deg",
    "altitude_m"
]


def prepare_movement_features(df):

    df = df.sort_values([
        "session_id",
        "trekker_id",
        "timestamp"
    ]).copy()

    groups = df.groupby([
        "session_id",
        "trekker_id"
    ])

    df["recent_speed_mps"] = groups[
        "speed_mps"
    ].transform(
        lambda x: x.rolling(
            10, min_periods=1
        ).mean()
    )

    df["speed_change_mps"] = groups[
        "speed_mps"
    ].diff().fillna(0)

    df["speed_variability"] = groups[
        "speed_mps"
    ].transform(
        lambda x: x.rolling(
            10, min_periods=1
        ).std()
    ).fillna(0)

    heading_difference = groups[
        "heading_deg"
    ].diff().fillna(0)

    df["heading_change_deg"] = np.abs(
        (heading_difference + 180) % 360 - 180
    )

    return df
