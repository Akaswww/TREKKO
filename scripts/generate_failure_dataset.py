
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "datasets/synthetic/trekko_telemetry.csv"

OUTPUT = ROOT / "datasets/processed/network_failure.csv"

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT)

groups = [
    "session_id",
    "source_node",
    "target_node"
]

df = df.sort_values(
    groups + ["timestamp", "packet_id"]
).reset_index(drop=True)

records = []

WINDOW = 5
FUTURE_WINDOW = 3

for _, group in df.groupby(groups):

    group = group.reset_index(drop=True)

    if len(group) < WINDOW + FUTURE_WINDOW:
        continue

    for i in range(WINDOW, len(group) - FUTURE_WINDOW + 1):

        past = group.iloc[i - WINDOW:i]

        future = group.iloc[i:i + FUTURE_WINDOW]

        latest = past.iloc[-1]

        current_delivery = past[
            "acknowledged_delivery"
        ].mean()

        # Focus on links that have recently been working.
        if current_delivery < 0.4:
            continue

        future_delivery = future[
            "acknowledged_delivery"
        ].mean()

        records.append({
            "session_id": latest["session_id"],

            "source_node": latest["source_node"],

            "target_node": latest["target_node"],

            "terrain": latest["terrain"],

            "distance_m": latest["distance_m"],

            "distance_change": (
                past["distance_m"].iloc[-1]
                - past["distance_m"].iloc[0]
            ),

            "rssi_mean": past[
                "previous_rssi_dbm"
            ].mean(),

            "rssi_change": (
                past["previous_rssi_dbm"].iloc[-1]
                - past["previous_rssi_dbm"].iloc[0]
            ),

            "snr_mean": past[
                "previous_snr_db"
            ].mean(),

            "snr_change": (
                past["previous_snr_db"].iloc[-1]
                - past["previous_snr_db"].iloc[0]
            ),

            "recent_delivery_ratio": current_delivery,

            "battery_percent": latest[
                "battery_percent"
            ],

            "relative_speed_mps": latest[
                "relative_speed_mps"
            ],

            "failure_risk": int(
                future_delivery <= 1 / 3
            )
        })

result = pd.DataFrame(records)

if result.empty:
    raise RuntimeError(
        "Not enough historical link observations."
    )

result.to_csv(OUTPUT, index=False)

print("\nTREKKO NETWORK FAILURE DATASET")
print("=" * 45)

print("Total records:", len(result))

print("\nTarget distribution:")

print(result["failure_risk"].value_counts())

print("\nFailure rate:")

print(
    round(result["failure_risk"].mean() * 100, 2),
    "%"
)

print("\nDataset saved:", OUTPUT)
