
import sys
from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.network.link_predictor import LinkPredictor


predictor = LinkPredictor()

neighbors = [
    {
        "node_id": "TRK-002",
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
        "node_id": "TRK-003",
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
        "node_id": "TRK-004",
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

results = []

print("\nTREKKO AI LINK PREDICTION")
print("=" * 45)

for node in neighbors:

    features = {
        key: value
        for key, value in node.items()
        if key != "node_id"
    }

    prediction = predictor.predict(**features)

    result = {
        "node_id": node["node_id"],
        **prediction
    }

    results.append(result)

    pprint(result, sort_dicts=False)

    print("-" * 45)


best = max(
    results,
    key=lambda x: x["delivery_probability"]
)

print("\nBEST RELAY CANDIDATE")

pprint(best, sort_dicts=False)
