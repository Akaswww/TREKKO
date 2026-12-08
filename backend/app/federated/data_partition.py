
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = ROOT / "datasets/synthetic/trekko_telemetry.csv"

NUMERIC_FEATURES = [
    "distance_m",
    "relative_speed_mps",
    "battery_percent",
    "previous_rssi_dbm",
    "previous_snr_db",
    "recent_delivery_ratio",
    "history_count"
]

TARGET = "acknowledged_delivery"


def encode_features(df):

    # Fixed scaling constants shared by every client.
    # No global fitting on private client datasets.

    numeric = np.column_stack([
        df["distance_m"] / 2000,
        df["relative_speed_mps"] / 2,
        df["battery_percent"] / 100,
        (df["previous_rssi_dbm"] + 120) / 60,
        df["previous_snr_db"] / 60,
        df["recent_delivery_ratio"],
        df["history_count"] / 20
    ])

    terrain = np.column_stack([
        (df["terrain"] == "open").astype(float),
        (df["terrain"] == "forest").astype(float),
        (df["terrain"] == "ridge").astype(float)
    ])

    X = np.concatenate(
        [numeric, terrain],
        axis=1
    ).astype(np.float32)

    y = df[TARGET].to_numpy(
        dtype=np.float32
    )

    return X, y


def load_federated_data():

    df = pd.read_csv(DATA_PATH)

    sessions = sorted(
        df["session_id"].unique()
    )

    if len(sessions) != 10:
        raise ValueError(
            "Expected 10 simulation sessions"
        )

    train = df[
        df["session_id"].isin(sessions[:6])
    ]

    validation = df[
        df["session_id"].isin(sessions[6:8])
    ]

    test = df[
        df["session_id"].isin(sessions[8:])
    ]

    clients = {}

    for node_id, group in train.groupby("source_node"):

        X, y = encode_features(group)

        clients[node_id] = {
            "X": X,
            "y": y
        }

    return {
        "clients": clients,
        "centralized": encode_features(train),
        "validation": encode_features(validation),
        "test": encode_features(test)
    }

