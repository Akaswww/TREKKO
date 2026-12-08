import os

os.environ["OMP_NUM_THREADS"] = "1"
import sys
from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.federated.predictor import FederatedLinkPredictor

from app.ml.network.link_predictor import LinkPredictor


federated = FederatedLinkPredictor()

xgboost = LinkPredictor()


scenarios = [
    {
        "name": "Open terrain",
        "distance_m": 300,
        "terrain": "open",
        "relative_speed_mps": 0.2,
        "battery_percent": 95,
        "previous_rssi_dbm": -85,
        "previous_snr_db": 35,
        "recent_delivery_ratio": 0.9,
        "history_count": 15
    },

    {
        "name": "Forest terrain",
        "distance_m": 800,
        "terrain": "forest",
        "relative_speed_mps": 0.4,
        "battery_percent": 95,
        "previous_rssi_dbm": -105,
        "previous_snr_db": 15,
        "recent_delivery_ratio": 0.6,
        "history_count": 12
    },

    {
        "name": "Mountain ridge",
        "distance_m": 1500,
        "terrain": "ridge",
        "relative_speed_mps": 0.6,
        "battery_percent": 95,
        "previous_rssi_dbm": -120,
        "previous_snr_db": 0,
        "recent_delivery_ratio": 0.2,
        "history_count": 10
    }
]


print("\nTREKKO FEDERATED LINK PREDICTION")
print("=" * 55)

for scenario in scenarios:

    print("\nScenario:", scenario["name"])

    features = {
        key: value
        for key, value in scenario.items()
        if key != "name"
    }

    print("\nXGBoost Prediction:")

    pprint(
        xgboost.predict(**features),
        sort_dicts=False
    )

    print("\nFederated Prediction:")

    pprint(
        federated.predict(**features),
        sort_dicts=False
    )

    print("-" * 55)
