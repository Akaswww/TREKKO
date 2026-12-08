
import sys
from pathlib import Path
from pprint import pprint

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.navigation.eta_predictor import ETAPredictor

from app.ml.navigation.eta_features import (
    prepare_eta_features,
    FEATURES
)


predictor = ETAPredictor()

df = pd.read_csv(
    ROOT / "datasets/synthetic/trekko_trajectories.csv"
)

df = prepare_eta_features(df)

trekker = df[
    (df["session_id"] == "NAV-109")
    & (df["trekker_id"] == "TRK-001")
].reset_index(drop=True)

print("\nTREKKO ETA PREDICTION TEST")
print("=" * 55)

for fraction in [0.25, 0.50, 0.75, 0.90]:

    index = int(
        (len(trekker) - 1) * fraction
    )

    row = trekker.iloc[index]

    features = {
        name: row[name]
        for name in FEATURES
    }

    prediction = predictor.predict(
        **features
    )

    print("\nJourney time progress:", fraction * 100, "%")

    print(
        "Remaining distance:",
        round(row["remaining_distance_m"] / 1000, 2),
        "km"
    )

    print(
        "Actual remaining time:",
        round(row["remaining_time_s"] / 60, 2),
        "minutes"
    )

    pprint(
        prediction,
        sort_dicts=False
    )

    print("-" * 55)
