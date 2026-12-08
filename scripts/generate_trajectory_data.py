
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.simulation.trajectory_simulator import (
    TrajectorySimulator
)


OUTPUT = ROOT / "datasets/synthetic"
OUTPUT.mkdir(parents=True, exist_ok=True)

all_records = []

print("\nTREKKO GPS TRAJECTORY SIMULATION")
print("=" * 50)

for seed in range(100, 110):

    simulator = TrajectorySimulator(seed=seed)

    route = simulator.generate_route(
        distance_m=10000 + (seed - 100) * 500
    )

    for i in range(20):

        trekker_id = f"TRK-{i+1:03d}"

        trajectory = simulator.simulate_trekker(
            trekker_id=trekker_id,
            route=route
        )

        all_records.append(trajectory)

    print(
        f"Session NAV-{seed}: "
        "20 trajectories generated"
    )

df = pd.concat(
    all_records,
    ignore_index=True
)

output_file = OUTPUT / "trekko_trajectories.csv"

df.to_csv(output_file, index=False)

print("\nDATASET SUMMARY")
print("=" * 50)

print("Total GPS records:", len(df))
print("Sessions:", df["session_id"].nunique())

print(
    "Total trajectories:",
    df.groupby(
        ["session_id", "trekker_id"]
    ).ngroups
)

print(
    "Average walking speed:",
    round(df["speed_mps"].mean(), 2),
    "m/s"
)

print(
    "Maximum altitude:",
    df["altitude_m"].max(),
    "metres"
)

print("\nMissing values:")
print(df.isnull().sum())

print("\nDataset saved:", output_file)
