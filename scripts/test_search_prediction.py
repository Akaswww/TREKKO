
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.safety.search_predictor import (
    MissingTrekkerPredictor
)

from app.simulation.trajectory_simulator import (
    TrajectorySimulator
)


OUTPUT = ROOT / "experiments/safety"
OUTPUT.mkdir(parents=True, exist_ok=True)

simulator = TrajectorySimulator(seed=100)

route = simulator.generate_route(
    distance_m=10000
)

route["latitude"] = (
    30.45 + route["y"] / 111320
)

route["longitude"] = (
    78.10 + route["x"] /
    (111320 * np.cos(np.radians(30.45)))
)

coordinates = list(zip(
    route["latitude"],
    route["longitude"]
))

last_position = route.iloc[200]

latitude = float(last_position["latitude"])
longitude = float(last_position["longitude"])

predictor = MissingTrekkerPredictor(
    num_particles=5000
)

results = []

print("\nTREKKO MISSING TREKKER SEARCH")
print("=" * 55)

for minutes in [5, 15, 30, 60]:

    result = predictor.predict(
        latitude=latitude,
        longitude=longitude,
        speed_mps=0.8,
        heading_deg=90,
        elapsed_seconds=minutes * 60,
        route_coordinates=coordinates
    )

    particles = pd.DataFrame(
        result.pop("particles")
    )

    results.append(result)

    print(f"\nCommunication lost: {minutes} minutes")

    for key, value in result.items():

        print(f"{key}: {value}")

    particles.to_csv(
        OUTPUT / f"search_particles_{minutes}min.csv",
        index=False
    )

    plt.figure(figsize=(11, 8))

    plt.hist2d(
        particles["longitude"],
        particles["latitude"],
        weights=particles["weight"],
        bins=70,
        cmap="hot_r"
    )

    plt.colorbar(
        label="Simulated probability mass per cell"
    )

    plt.plot(
        route["longitude"],
        route["latitude"],
        color="green",
        linewidth=1.5,
        label="Planned trail"
    )

    plt.scatter(
        longitude,
        latitude,
        color="blue",
        marker="*",
        s=200,
        label="Last known location"
    )

    plt.xlabel("Longitude")
    plt.ylabel("Latitude")

    plt.title(
        f"TREKKO Search Distribution - {minutes} Minutes\n"
        "Synthetic Motion Prediction"
    )

    plt.legend()
    plt.tight_layout()

    plt.savefig(
        OUTPUT / f"search_heatmap_{minutes}min.png",
        dpi=200
    )

    plt.close()


pd.DataFrame(results).to_csv(
    OUTPUT / "search_prediction_summary.csv",
    index=False
)

print("\nSearch prediction files saved:", OUTPUT)
