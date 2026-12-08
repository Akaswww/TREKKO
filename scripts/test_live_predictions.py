
import sys

from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.services.live_data_provider import (
    LiveDataProvider
)

from app.services.live_predictions import (
    LivePredictionEngine
)

from app.ml.navigation.route_deviation import (
    RouteDeviationDetector
)


provider = LiveDataProvider("LIVE-001")

route = provider.get_route()

coordinates = [
    (p["latitude"], p["longitude"])
    for p in route["coordinates"]
]

detector = RouteDeviationDetector(
    coordinates
)

engine = LivePredictionEngine(
    provider,
    detector
)

trekker_id = "TRK-001"

print("\nTREKKO LIVE PREDICTIVE AI")
print("=" * 55)

tests = {
    "ETA Prediction": engine.get_eta,
    "Movement Anomaly": engine.get_movement,
    "Fatigue Indicator": engine.get_fatigue,
    "Group Separation": engine.get_separation
}

for name, function in tests.items():

    print("\n", name)

    result = function(trekker_id)

    pprint(result, sort_dicts=False)

    print("-" * 55)

print("\nLive prediction tests completed.")
