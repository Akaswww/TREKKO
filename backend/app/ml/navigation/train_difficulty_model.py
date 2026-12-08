
import json
from pathlib import Path

import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from xgboost import XGBRegressor


ROOT = Path(__file__).resolve().parents[4]

DATA = ROOT / "datasets/synthetic/trek_difficulty.csv"

MODEL_DIR = ROOT / "models/navigation"
OUTPUT = ROOT / "experiments/navigation"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA)

TARGET = "difficulty_score"

X = df.drop(columns=[TARGET])
y = df[TARGET]

X_train, X_temp, y_train, y_temp = train_test_split(
    X, y,
    test_size=0.4,
    random_state=42
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp,
    test_size=0.5,
    random_state=42
)


def evaluate(y, predictions):

    predictions = np.clip(predictions, 0, 100)

    return {
        "mae": float(
            mean_absolute_error(y, predictions)
        ),
        "rmse": float(
            np.sqrt(
                mean_squared_error(y, predictions)
            )
        ),
        "r2": float(
            r2_score(y, predictions)
        )
    }


models = {
    "Linear Regression": LinearRegression(),

    "Random Forest": RandomForestRegressor(
        n_estimators=100,
        max_depth=12,
        random_state=42,
        n_jobs=2
    ),

    "XGBoost": XGBRegressor(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        random_state=42,
        n_jobs=2
    )
}

best_model = None
best_name = None
best_mae = float("inf")

results = {}

print("\nTREKKO DIFFICULTY PREDICTION")
print("=" * 50)

print("Training:", len(X_train))
print("Validation:", len(X_val))
print("Testing:", len(X_test))

for name, model in models.items():

    print(f"\nTraining {name}...")

    model.fit(X_train, y_train)

    metrics = evaluate(
        y_val,
        model.predict(X_val)
    )

    results[name] = metrics

    for key, value in metrics.items():
        print(f"{key}: {value:.4f}")

    if metrics["mae"] < best_mae:

        best_mae = metrics["mae"]
        best_model = model
        best_name = name


test_results = evaluate(
    y_test,
    best_model.predict(X_test)
)

print("\nBEST MODEL:", best_name)

print("\nFINAL TEST RESULTS")

for key, value in test_results.items():
    print(f"{key}: {value:.4f}")

joblib.dump(
    best_model,
    MODEL_DIR / "difficulty_predictor.joblib"
)

report = {
    "data_source": "synthetic_rule_based",
    "best_model": best_name,
    "validation_results": results,
    "test_results": test_results
}

with open(
    OUTPUT / "difficulty_model_results.json", "w"
) as file:

    json.dump(report, file, indent=4)

pd.DataFrame(results).T.to_csv(
    OUTPUT / "difficulty_model_comparison.csv"
)

print("\nDifficulty model saved successfully.")
