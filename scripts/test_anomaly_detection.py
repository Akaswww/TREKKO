
import sys
from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.safety.anomaly_detector import (
    MovementAnomalyDetector
)


detector = MovementAnomalyDetector()

normal = {
    "speed_mps": 0.9,
    "recent_speed_mps": 0.85,
    "speed_change_mps": 0.05,
    "speed_variability": 0.08,
    "heading_change_deg": 2,
    "rest_duration_s": 0,
    "slope_deg": 10,
    "altitude_m": 3000
}

scenarios = {

    "Normal trekking": normal,

    "Normal rest": {
        **normal,
        "speed_mps": 0,
        "recent_speed_mps": 0,
        "speed_change_mps": 0,
        "rest_duration_s": 180
    },

    "Prolonged inactivity": {
        **normal,
        "speed_mps": 0,
        "recent_speed_mps": 0,
        "speed_change_mps": 0,
        "speed_variability": 0,
        "rest_duration_s": 3600
    },

    "Sudden slowdown": {
        **normal,
        "speed_mps": 0.1,
        "recent_speed_mps": 0.9,
        "speed_change_mps": -1.1,
        "speed_variability": 0.4
    },

    "Unexpected direction change": {
        **normal,
        "heading_change_deg": 170
    },

    "Unusually fast movement": {
        **normal,
        "speed_mps": 5.5,
        "recent_speed_mps": 3.2,
        "speed_change_mps": 2.5,
        "speed_variability": 1.8
    }
}

print("\nTREKKO MOVEMENT ANOMALY DETECTION")
print("=" * 55)

for name, features in scenarios.items():

    print("\nScenario:", name)

    result = detector.predict(**features)

    pprint(result, sort_dicts=False)

    print("-" * 55)
