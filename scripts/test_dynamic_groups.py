
import sys
import json
from pathlib import Path
from pprint import pprint

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.safety.dynamic_groups import (
    DynamicGroupFormation
)


OUTPUT = ROOT / "experiments/safety"
OUTPUT.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(42)

records = []

centers = [
    (30.4500, 78.1000),
    (30.4540, 78.1040),
    (30.4580, 78.1080)
]

current_time = 300

node_id = 1

# Three groups of 15 trekkers.
for latitude, longitude in centers:

    for _ in range(15):

        records.append({
            "trekker_id": f"TRK-{node_id:03d}",
            "latitude": (
                latitude + rng.normal(0, 0.00015)
            ),
            "longitude": (
                longitude + rng.normal(0, 0.00015)
            ),
            "speed_mps": float(
                rng.uniform(0.5, 1.2)
            ),
            "timestamp": 300
        })

        node_id += 1


# Three isolated trekkers.
for latitude, longitude in [
    (30.4620, 78.1120),
    (30.4460, 78.0960),
    (30.4500, 78.1100)
]:

    records.append({
        "trekker_id": f"TRK-{node_id:03d}",
        "latitude": latitude,
        "longitude": longitude,
        "speed_mps": 0.6,
        "timestamp": 300
    })

    node_id += 1


# Two trekkers with outdated GPS observations.
for _ in range(2):

    records.append({
        "trekker_id": f"TRK-{node_id:03d}",
        "latitude": 30.455,
        "longitude": 78.105,
        "speed_mps": 0.7,
        "timestamp": 100
    })

    node_id += 1


df = pd.DataFrame(records)

engine = DynamicGroupFormation()

result = engine.detect(
    df,
    current_time=current_time
)

print("\nTREKKO DYNAMIC GROUP FORMATION")
print("=" * 55)

print("Total trekkers:", result["total_trekkers"])
print("Active trekkers:", result["active_trekkers"])
print("Groups detected:", result["total_groups"])

for group in result["groups"]:

    print("\nDetected group:")

    pprint(group, sort_dicts=False)

print("\nIsolated trekkers:")
print(result["isolated_trekkers"])

print("\nUnavailable trekkers:")
print(result["unavailable_trekkers"])

with open(
    OUTPUT / "dynamic_group_results.json", "w"
) as file:

    json.dump(result, file, indent=4)


plt.figure(figsize=(11, 8))

for group in result["groups"]:

    members = df[
        df["trekker_id"].isin(group["members"])
    ]

    plt.scatter(
        members["longitude"],
        members["latitude"],
        s=50,
        label=group["group_id"]
    )

    plt.annotate(
        group["group_id"],
        (
            group["center_longitude"],
            group["center_latitude"]
        )
    )


isolated = df[
    df["trekker_id"].isin(
        result["isolated_trekkers"]
    )
]

plt.scatter(
    isolated["longitude"],
    isolated["latitude"],
    marker="x",
    color="red",
    s=100,
    label="Isolated trekkers"
)


unavailable = df[
    df["trekker_id"].isin(
        result["unavailable_trekkers"]
    )
]

plt.scatter(
    unavailable["longitude"],
    unavailable["latitude"],
    marker="s",
    color="gray",
    s=70,
    label="Outdated GPS"
)

plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("TREKKO - Dynamic Trekking Groups")
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "dynamic_groups.png",
    dpi=200
)

plt.close()

print("\nResults saved:", OUTPUT)
