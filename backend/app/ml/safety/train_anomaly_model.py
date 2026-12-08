
import json
from pathlib import Path

import pandas as pd
import joblib

from sklearn.ensemble import IsolationForest

from movement_features import (
    prepare_movement_features,
    FEATURES
)


ROOT = Path(__file__).resolve().parents[4]

DATA = (
    ROOT / "datasets/synthetic/trekko_trajectories.csv"
)

MODEL_DIR = ROOT / "models/safety"
OUTPUT = ROOT / "experiments/safety"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA)

df = prepare_movement_features(df)

# Exclude observations at the completed destination.
df = df[df["remaining_distance_m"] > 0]

sessions = sorted(
    df["session_id"].unique()
)

train = df[
    df["session_id"].isin(sessions[:6])
].copy()

validation = df[
    df["session_id"].isin(sessions[6:8])
].copy()

test = df[
    df["session_id"].isin(sessions[8:])
].copy()

print("\nTREKKO MOVEMENT ANOMALY AI")
print("=" * 50)

print("Training observations:", len(train))
print("Validation observations:", len(validation))
print("Testing observations:", len(test))

model = IsolationForest(
    n_estimators=200,
    contamination=0.03,
    max_samples=2048,
    random_state=42,
    n_jobs=2
)

print("\nTraining Isolation Forest...")

model.fit(train[FEATURES])

validation["anomaly_score"] = (
    -model.decision_function(
        validation[FEATURES]
    )
)

validation["is_anomaly"] = (
    model.predict(validation[FEATURES]) == -1
).astype(int)

test["anomaly_score"] = (
    -model.decision_function(
        test[FEATURES]
    )
)

test["is_anomaly"] = (
    model.predict(test[FEATURES]) == -1
).astype(int)

print("\nNORMAL TEST DATA RESULTS")

print("Total observations:", len(test))

print(
    "Flagged observations:",
    test["is_anomaly"].sum()
)

flagged_rate = float(
    test["is_anomaly"].mean()
)

print(
    "Flagged percentage:",
    round(flagged_rate * 100, 2),
    "%"
)

joblib.dump(
    model,
    MODEL_DIR / "movement_anomaly.joblib"
)

test.to_csv(
    OUTPUT / "movement_anomaly_results.csv",
    index=False
)

report = {
    "algorithm": "Isolation Forest",
    "data_source": "synthetic",
    "training_samples": len(train),
    "validation_samples": len(validation),
    "testing_samples": len(test),
    "contamination": 0.03,
    "test_flagged_rate": flagged_rate,
    "features": FEATURES
}

with open(
    OUTPUT / "anomaly_model_results.json", "w"
) as file:

    json.dump(report, file, indent=4)

print("\nAnomaly model saved successfully.")
