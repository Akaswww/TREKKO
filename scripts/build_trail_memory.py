
import sys
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.navigation.trail_memory import TrailMemory


OUTPUT = ROOT / "experiments/navigation"
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    ROOT / "datasets/synthetic/trekko_trajectories.csv"
)

# Use one simulated route for the initial experiment.
route = df[df["session_id"] == "NAV-100"].copy()

memory = TrailMemory(
    radius_m=50,
    min_samples=5,
    min_visitors=3
)

clusters, events = memory.discover_rest_points(route)

print("\nTREKKO AI TRAIL MEMORY")
print("=" * 50)

print("GPS observations:", len(route))

print(
    "Historical journeys:",
    route["trekker_id"].nunique()
)

print("Rest events:", len(events))

print("Discovered rest points:", len(clusters))

if not clusters.empty:

    print("\nHISTORICAL REST LOCATIONS")

    print(
        clusters.sort_values(
            "historical_visits",
            ascending=False
        ).head(10).to_string(index=False)
    )

clusters.to_csv(
    OUTPUT / "trail_rest_points.csv",
    index=False
)

events.to_csv(
    OUTPUT / "trail_rest_events.csv",
    index=False
)

plt.figure(figsize=(13, 8))

for _, group in route.groupby("trekker_id"):

    plt.plot(
        group["longitude"],
        group["latitude"],
        alpha=0.2,
        color="gray"
    )

if not events.empty:

    plt.scatter(
        events["longitude"],
        events["latitude"],
        s=12,
        alpha=0.4,
        label="Historical rest events"
    )

if not clusters.empty:

    plt.scatter(
        clusters["longitude"],
        clusters["latitude"],
        s=clusters["historical_visits"] * 25,
        marker="*",
        color="red",
        label="Discovered rest points"
    )

    for _, row in clusters.iterrows():

        plt.annotate(
            row["rest_point_id"],
            (row["longitude"], row["latitude"]),
            fontsize=7
        )

plt.xlabel("Longitude")
plt.ylabel("Latitude")

plt.title(
    "TREKKO AI Trail Memory - DBSCAN"
)

plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "trail_memory_map.png",
    dpi=200
)

plt.close()

print("\nTrail memory files saved:", OUTPUT)
