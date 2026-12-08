
import sys
from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.network.failure_predictor import FailurePredictor


predictor = FailurePredictor()

scenarios = [
    {
        "name": "Stable connection",
        "distance_m": 300,
        "distance_change": 10,
        "terrain": "open",
        "rssi_mean": -90,
        "rssi_change": -2,
        "snr_mean": 30,
        "snr_change": -2,
        "recent_delivery_ratio": 1.0,
        "battery_percent": 95,
        "relative_speed_mps": 0.1
    },
    {
        "name": "Deteriorating connection",
        "distance_m": 900,
        "distance_change": 200,
        "terrain": "forest",
        "rssi_mean": -105,
        "rssi_change": -12,
        "snr_mean": 15,
        "snr_change": -12,
        "recent_delivery_ratio": 0.6,
        "battery_percent": 95,
        "relative_speed_mps": 0.7
    },
    {
        "name": "Potential connection failure",
        "distance_m": 1500,
        "distance_change": 400,
        "terrain": "ridge",
        "rssi_mean": -120,
        "rssi_change": -20,
        "snr_mean": 0,
        "snr_change": -20,
        "recent_delivery_ratio": 0.4,
        "battery_percent": 95,
        "relative_speed_mps": 1.2
    }
]

print("\nTREKKO NETWORK FAILURE PREDICTION")
print("=" * 50)

for scenario in scenarios:

    print("\nScenario:", scenario["name"])

    features = {
        key: value
        for key, value in scenario.items()
        if key != "name"
    }

    result = predictor.predict(**features)

    pprint(result, sort_dicts=False)

    print("-" * 50)
