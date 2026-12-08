
import sys
import json
from pathlib import Path
from pprint import pprint

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.navigation.gpx_manager import GPXManager

from app.ml.navigation.route_deviation import (
    RouteDeviationDetector
)

OUTPUT = ROOT / "datasets/routes"
EXPERIMENTS = ROOT / "experiments/navigation"

EXPERIMENTS.mkdir(parents=True, exist_ok=True)

manager = GPXManager()

route = manager.load_route(
    OUTPUT / "sample_trek.gpx"
)

print("\nTREKKO GPX ROUTE MANAGER")
print("=" * 55)

summary = {
    key: value
    for key, value in route.items()
    if key != "coordinates"
}

pprint(summary, sort_dicts=False)

with open(
    OUTPUT / "sample_trek.json", "w"
) as file:
    json.dump(route, file, indent=2)

with open(
    OUTPUT / "sample_trek.geojson", "w"
) as file:
    json.dump(
        manager.to_geojson(route),
        file,
        indent=2
    )

coordinates = [
    (p["latitude"], p["longitude"])
    for p in route["coordinates"]
]

detector = RouteDeviationDetector(coordinates)

sample = route["coordinates"][150]

print("\nROUTE DEVIATION INTEGRATION")

result = detector.detect(
    sample["latitude"],
    sample["longitude"]
)

pprint(result, sort_dicts=False)

distances = [
    p["distance_covered_m"] / 1000
    for p in route["coordinates"]
]

elevations = [
    p["altitude_m"]
    for p in route["coordinates"]
]

plt.figure(figsize=(12, 5))

plt.plot(distances, elevations)

plt.fill_between(
    distances,
    elevations,
    min(elevations),
    alpha=0.2
)

plt.xlabel("Distance (km)")
plt.ylabel("Altitude (m)")
plt.title("TREKKO - Imported GPX Elevation Profile")
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    EXPERIMENTS / "gpx_elevation_profile.png",
    dpi=200
)

plt.close()

print("\nGPX, JSON and GeoJSON files ready.")

