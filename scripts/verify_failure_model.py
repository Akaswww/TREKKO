
from pathlib import Path

import pandas as pd
import joblib

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "datasets/processed/network_failure.csv"
)

model = joblib.load(
    ROOT / "models/network/failure_predictor.joblib"
)

sessions = sorted(df["session_id"].unique())

test = df[
    df["session_id"].isin(sessions[8:])
].copy()

features = list(model.feature_names_in_)

test["predicted_failure_probability"] = (
    model.predict_proba(test[features])[:, 1]
)

columns = [
    "distance_m",
    "terrain",
    "rssi_mean",
    "rssi_change",
    "recent_delivery_ratio",
    "failure_risk",
    "predicted_failure_probability"
]

print("\nLOWEST FAILURE PROBABILITIES")
print("=" * 60)

print(
    test.nsmallest(
        5, "predicted_failure_probability"
    )[columns].to_string(index=False)
)

print("\nHIGHEST FAILURE PROBABILITIES")
print("=" * 60)

print(
    test.nlargest(
        5, "predicted_failure_probability"
    )[columns].to_string(index=False)
)

print("\nPROBABILITY DISTRIBUTION")

print(
    test["predicted_failure_probability"].describe()
)

print("\nACTUAL FAILURE RATE BY RISK CATEGORY")

test["risk_category"] = pd.cut(
    test["predicted_failure_probability"],
    bins=[0, 0.4, 0.75, 1],
    labels=["LOW", "MODERATE", "HIGH"],
    include_lowest=True
)

print(
    test.groupby(
        "risk_category", observed=True
    )["failure_risk"].agg(["count", "mean"])
)

test.to_csv(
    ROOT / "experiments/network/failure_predictions.csv",
    index=False
)
