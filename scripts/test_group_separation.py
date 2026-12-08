
import sys
from pathlib import Path
from pprint import pprint

import pandas as pd
import numpy as np

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.safety.group_separation import (
    GroupSeparationPredictor
)


OUTPUT = ROOT / "experiments/safety"
OUTPUT.mkdir(parents=True, exist_ok=True)

predictor = GroupSeparationPredictor()

rng = np.random.default_rng(42)

scenarios = {
    "Group moving together": (15, 0.0),
    "Gradually falling behind": (20, 0.3),
    "Rapid separation": (30, 0.8),
    "Returning towards group": (300, -0.7)
}

results = []
histories = []

print("\nTREKKO GROUP SEPARATION AI")
print("=" * 55)

for name, (initial_gap, rate) in scenarios.items():

    records = []

    for timestamp in range(0, 301, 30):

        group_position = timestamp * 1.0

        gap = max(
            0,
            initial_gap + rate * timestamp
        )

        for i in range(5):

            trekker_id = f"TRK-{i+1:03d}"

            if i == 4:

                position = group_position - gap

            else:

                position = (
                    group_position
                    + rng.normal(0, 5)
                )

            latitude = (
                30.45 + position / 111320
            )

            longitude = (
                78.10 + rng.normal(0, 2) / 96000
            )

            records.append({
                "session_id": "GROUP-TEST",
                "trekker_id": trekker_id,
                "timestamp": timestamp,
                "latitude": latitude,
                "longitude": longitude
            })

        histories.append({
            "scenario": name,
            "timestamp": timestamp,
            "simulated_gap_m": gap
        })

    df = pd.DataFrame(records)

    result = predictor.predict(
        df,
        trekker_id="TRK-005"
    )

    print("\nScenario:", name)

    pprint(result, sort_dicts=False)

    results.append({
        "scenario": name,
        **result
    })

    print("-" * 55)


pd.DataFrame(results).to_csv(
    OUTPUT / "group_separation_results.csv",
    index=False
)

history_df = pd.DataFrame(histories)

history_df.to_csv(
    OUTPUT / "group_separation_history.csv",
    index=False
)

plt.figure(figsize=(11, 6))

for name, group in history_df.groupby("scenario"):

    plt.plot(
        group["timestamp"] / 60,
        group["simulated_gap_m"],
        marker="o",
        label=name
    )

plt.axhline(
    100,
    linestyle="--",
    color="orange",
    label="Warning threshold"
)

plt.axhline(
    250,
    linestyle="--",
    color="red",
    label="High separation threshold"
)

plt.xlabel("Elapsed time (minutes)")
plt.ylabel("Group separation (metres)")
plt.title("TREKKO - Group Separation Scenarios")
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "group_separation.png",
    dpi=200
)

plt.close()

print("\nResults saved:", OUTPUT)
