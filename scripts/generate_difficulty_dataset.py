
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "datasets/synthetic"
OUTPUT.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(42)

records = []

for i in range(20000):

    distance = rng.uniform(3, 35)
    elevation = rng.uniform(100, 2500)
    altitude = rng.uniform(1500, 5500)

    slope = rng.uniform(3, 30)

    terrain = int(rng.integers(1, 6))
    experience = int(rng.integers(1, 6))
    fitness = int(rng.integers(1, 6))

    previous_altitude = rng.uniform(1500, 5500)
    backpack = rng.uniform(2, 18)

    altitude_gap = max(
        0, altitude - previous_altitude
    )

    # Synthetic difficulty scoring assumptions.
    score = (
        10
        + 0.9 * distance
        + 0.009 * elevation
        + 0.004 * max(0, altitude - 2500)
        + 0.6 * slope
        + 4 * terrain
        + 0.7 * backpack
        + 0.003 * altitude_gap
        - 4 * experience
        - 4 * fitness
    )

    score += rng.normal(0, 5)

    score = np.clip(score, 0, 100)

    records.append({
        "distance_km": round(distance, 2),
        "elevation_gain_m": round(elevation, 2),
        "max_altitude_m": round(altitude, 2),
        "average_slope_deg": round(slope, 2),
        "terrain_difficulty": terrain,
        "experience_level": experience,
        "fitness_level": fitness,
        "previous_max_altitude_m": round(
            previous_altitude, 2
        ),
        "backpack_weight_kg": round(backpack, 2),
        "difficulty_score": round(float(score), 2)
    })

df = pd.DataFrame(records)

output_file = OUTPUT / "trek_difficulty.csv"

df.to_csv(output_file, index=False)

print("\nTREKKO PERSONALIZED DIFFICULTY DATASET")
print("=" * 50)

print("Total records:", len(df))
print("\nDataset statistics:")
print(df.describe().round(2))

print("\nMissing values:")
print(df.isnull().sum())

print("\nDataset saved:", output_file)
