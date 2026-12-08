
import sys
from pathlib import Path
from pprint import pprint

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.simulation.trajectory_simulator import (
    TrajectorySimulator
)

from app.ml.navigation.route_deviation import (
    RouteDeviationDetector
)


OUTPUT = ROOT / "experiments/navigation"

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

detector = RouteDeviationDetector(
    coordinates
)

scenarios = [
    ("Normal movement", 80, 10),
    ("Small deviation", 160, 50),
    ("Off trail", 260, 100),
    ("Large deviation", 350, 250)
]

results = []

print("\nTREKKO ROUTE DEVIATION DETECTION")
print("=" * 55)

for name, index, offset in scenarios:

    latitude, longitude = coordinates[index]

    x, y = detector.transformer.transform(
        longitude,
        latitude
    )

    # Create an offset perpendicular to the local trail.
    a = detector.transformer.transform(
        coordinates[index - 1][1],
        coordinates[index - 1][0]
    )

    b = detector.transformer.transform(
        coordinates[index + 1][1],
        coordinates[index + 1][0]
    )

    dx = b[0] - a[0]
    dy = b[1] - a[1]

    length = np.hypot(dx, dy)

    test_x = x - dy / length * offset
    test_y = y + dx / length * offset

    test_lon, test_lat = (
        detector.inverse_transformer.transform(
            test_x, test_y
        )
    )

    result = detector.detect(
        test_lat, test_lon
    )

    result["scenario"] = name

    result["simulated_offset_m"] = offset

    results.append(result)

    print("\nScenario:", name)

    pprint(result, sort_dicts=False)

    print("-" * 55)


df = pd.DataFrame(results)

df.to_csv(
    OUTPUT / "route_deviation_results.csv",
    index=False
)

colors = {
    "ON_TRAIL": "green",
    "CAUTION": "orange",
    "OFF_TRAIL": "red",
    "HIGH_DEVIATION": "darkred"
}

plt.figure(figsize=(14, 8))

route_x, route_y = detector.route.xy

plt.plot(
    route_x,
    route_y,
    color="green",
    linewidth=2,
    label="Planned trail"
)

for result in results:

    x, y = detector.transformer.transform(
        result["longitude"],
        result["latitude"]
    )

    nearest_x, nearest_y = (
        detector.transformer.transform(
            result["nearest_trail_longitude"],
            result["nearest_trail_latitude"]
        )
    )

    color = colors[result["status"]]

    plt.scatter(
        x, y,
        color=color,
        s=100
    )

    plt.plot(
        [x, nearest_x],
        [y, nearest_y],
        color=color,
        linestyle="--"
    )

    plt.annotate(
        f"{result['scenario']}\n"
        f"{result['deviation_m']} m",
        (x, y),
        xytext=(5, 15),
        textcoords="offset points",
        fontsize=9
    )

plt.xlabel("Local X coordinate (metres)")
plt.ylabel("Local Y coordinate (metres)")
plt.title("TREKKO - Route Deviation Detection")
plt.axis("equal")
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "route_deviation_map.png",
    dpi=200
)

plt.close()

print("\nRoute deviation results saved:", OUTPUT)
