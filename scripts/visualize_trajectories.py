
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "experiments/navigation"
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    ROOT / "datasets/synthetic/trekko_trajectories.csv"
)

session = df[df["session_id"] == "NAV-100"]

plt.figure(figsize=(12, 7))

for trekker_id, group in session.groupby("trekker_id"):

    plt.plot(
        group["longitude"],
        group["latitude"],
        alpha=0.5,
        label=trekker_id
    )

plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("TREKKO - Simulated GPS Trajectories")
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "gps_trajectories.png",
    dpi=200
)

plt.close()

trekker = session[
    session["trekker_id"] == "TRK-001"
]

plt.figure(figsize=(12, 5))

plt.plot(
    trekker["distance_covered_m"] / 1000,
    trekker["altitude_m"]
)

plt.xlabel("Distance covered (km)")
plt.ylabel("Altitude (m)")
plt.title("TREKKO - Trek Elevation Profile")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT / "elevation_profile.png",
    dpi=200
)

plt.close()

plt.figure(figsize=(12, 5))

plt.plot(
    trekker["timestamp"] / 3600,
    trekker["speed_mps"]
)

plt.xlabel("Time (hours)")
plt.ylabel("Walking speed (m/s)")
plt.title("TREKKO - Trekker Movement Profile")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT / "movement_profile.png",
    dpi=200
)

plt.close()

print("All trajectory visualizations saved:", OUTPUT)
