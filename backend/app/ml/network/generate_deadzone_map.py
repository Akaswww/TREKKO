
import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.network.deadzone_mapper import DeadZoneMapper


OUTPUT = ROOT / "experiments/network"
OUTPUT.mkdir(parents=True, exist_ok=True)

mapper = DeadZoneMapper()

GRID_SIZE = 60

SOURCE_X = 1500
SOURCE_Y = 1500

print("\nTREKKO AI DEAD-ZONE MAPPING")
print("=" * 50)

df = mapper.generate_map(
    source_x=SOURCE_X,
    source_y=SOURCE_Y,
    battery_percent=95,
    grid_size=GRID_SIZE
)

df.to_csv(
    OUTPUT / "deadzone_predictions.csv",
    index=False
)

print("Total geographical points:", len(df))

print("\nCoverage distribution:")
print(df["coverage_status"].value_counts())

print("\nCoverage percentage by category:")
print(
    df["coverage_status"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

print("\nAverage predicted coverage:")
print(
    round(df["coverage_percentage"].mean(), 2),
    "%"
)

coverage = df["coverage_percentage"].to_numpy()

coverage = coverage.reshape(
    GRID_SIZE, GRID_SIZE
)

coverage = np.ma.masked_invalid(coverage)

plt.figure(figsize=(11, 9))

cmap = plt.get_cmap("RdYlGn").copy()
cmap.set_bad("lightgray")

plt.imshow(
    coverage,
    origin="lower",
    extent=[0, 3000, 0, 3000],
    cmap=cmap,
    vmin=0,
    vmax=100,
    interpolation="nearest"
)

plt.colorbar(
    label="Predicted ACK delivery probability (%)"
)

plt.scatter(
    SOURCE_X,
    SOURCE_Y,
    color="blue",
    marker="*",
    s=250,
    edgecolors="white",
    label="TREKKO Transmitter"
)

plt.xlabel("X coordinate (metres)")
plt.ylabel("Y coordinate (metres)")

plt.title(
    "TREKKO AI Communication Coverage Map\n"
    "Synthetic Terrain - XGBoost Prediction"
)

plt.legend()
plt.tight_layout()

plt.savefig(
    OUTPUT / "deadzone_heatmap.png",
    dpi=200
)

plt.close()

print("\nFiles generated:")
print(OUTPUT / "deadzone_predictions.csv")
print(OUTPUT / "deadzone_heatmap.png")
