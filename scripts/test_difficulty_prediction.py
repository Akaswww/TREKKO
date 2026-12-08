
import sys
from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.navigation.difficulty_predictor import (
    DifficultyPredictor
)

predictor = DifficultyPredictor()

route = {
    "distance_km": 18,
    "elevation_gain_m": 1500,
    "max_altitude_m": 4200,
    "average_slope_deg": 18,
    "terrain_difficulty": 4,
    "backpack_weight_kg": 10
}

trekkers = [
    {
        "name": "Beginner",
        "experience_level": 1,
        "fitness_level": 2,
        "previous_max_altitude_m": 2200
    },
    {
        "name": "Intermediate",
        "experience_level": 3,
        "fitness_level": 3,
        "previous_max_altitude_m": 3500
    },
    {
        "name": "Experienced",
        "experience_level": 5,
        "fitness_level": 5,
        "previous_max_altitude_m": 5000
    }
]

print("\nTREKKO PERSONALIZED TREK DIFFICULTY")
print("=" * 50)

for trekker in trekkers:

    profile = {
        key: value
        for key, value in trekker.items()
        if key != "name"
    }

    result = predictor.predict(
        **route,
        **profile
    )

    print("\nTrekker:", trekker["name"])

    pprint(result, sort_dicts=False)

    print("-" * 50)
