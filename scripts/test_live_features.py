
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.services.live_data_provider import LiveDataProvider

from app.services.live_features import LiveFeatureEngineer

from app.ml.navigation.route_deviation import (
    RouteDeviationDetector
)


provider = LiveDataProvider("LIVE-001")

route = provider.get_route()

coordinates = [
    (p["latitude"], p["longitude"])
    for p in route["coordinates"]
]

detector = RouteDeviationDetector(coordinates)

engine = LiveFeatureEngineer(
    detector,
    route
)

history = provider.get_history("TRK-001")

print("\nTREKKO LIVE FEATURE ENGINEERING")
print("=" * 55)

print("GPS observations:", len(history))

if len(history) < 2:

    print("Waiting for more GPS observations.")
    sys.exit(0)

features = engine.prepare(history)

columns = [
    "timestamp",
    "speed_mps",
    "altitude_m",
    "elapsed_time_s",
    "distance_covered_m",
    "remaining_distance_m",
    "elevation_gain_m",
    "slope_deg",
    "is_resting",
    "rest_duration_s",
    "history_gap"
]

print("\nLATEST ENGINEERED FEATURES")

print(
    features[columns]
    .tail(10)
    .round(3)
    .to_string(index=False)
)

print("\nLATEST OBSERVATION")

print(
    features[columns]
    .iloc[-1]
    .to_dict()
)

print("\nFeature engineering completed.")
