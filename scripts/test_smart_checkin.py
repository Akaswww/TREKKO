
import sys
from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.safety.smart_checkin import SmartCheckIn


engine = SmartCheckIn()

scenarios = {
    "Normal trekking": {
        "seconds_since_last_update": 30
    },

    "Delayed GPS update": {
        "seconds_since_last_update": 65
    },

    "Stale GPS location": {
        "seconds_since_last_update": 100
    },

    "Route deviation": {
        "seconds_since_last_update": 20,
        "route_status": "OFF_TRAIL"
    },

    "Group separation": {
        "seconds_since_last_update": 30,
        "group_status": "HIGH_SEPARATION"
    },

    "Unusual movement": {
        "seconds_since_last_update": 30,
        "movement_anomaly": True
    },

    "Elevated fatigue indicator": {
        "seconds_since_last_update": 30,
        "fatigue_score": 45
    },

    "Predicted network failure": {
        "seconds_since_last_update": 30,
        "network_failure_probability": 0.85
    },

    "Communication lost": {
        "seconds_since_last_update": 360
    },

    "Manual SOS": {
        "seconds_since_last_update": 10,
        "sos_active": True
    }
}

print("\nTREKKO SMART SAFETY ENGINE")
print("=" * 55)

for name, features in scenarios.items():

    print("\nScenario:", name)

    result = engine.evaluate(**features)

    pprint(result, sort_dicts=False)

    print("-" * 55)
