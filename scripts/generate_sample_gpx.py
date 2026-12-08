
import sys
from pathlib import Path

import numpy as np
import gpxpy.gpx

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.simulation.trajectory_simulator import (
    TrajectorySimulator
)

OUTPUT = ROOT / "datasets/routes"
OUTPUT.mkdir(parents=True, exist_ok=True)

simulator = TrajectorySimulator(seed=100)

route = simulator.generate_route(
    distance_m=12000
)

gpx = gpxpy.gpx.GPX()

gpx.name = "TREKKO Synthetic Mountain Trail"

track = gpxpy.gpx.GPXTrack()

gpx.tracks.append(track)

segment = gpxpy.gpx.GPXTrackSegment()

track.segments.append(segment)

for _, row in route.iterrows():

    latitude = 30.45 + row["y"] / 111320

    longitude = (
        78.10
        + row["x"] /
        (111320 * np.cos(np.radians(30.45)))
    )

    segment.points.append(
        gpxpy.gpx.GPXTrackPoint(
            latitude=float(latitude),
            longitude=float(longitude),
            elevation=float(row["altitude_m"])
        )
    )

file_path = OUTPUT / "sample_trek.gpx"

with open(file_path, "w", encoding="utf-8") as file:
    file.write(gpx.to_xml())

print("\nTREKKO SAMPLE GPX GENERATED")
print("=" * 50)
print("Route points:", len(segment.points))
print("Saved:", file_path)
