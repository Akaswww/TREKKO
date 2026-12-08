
import json
from pathlib import Path

import numpy as np
import pandas as pd
import joblib

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from xgboost import XGBRegressor

from eta_features import (
    prepare_eta_features,
    FEATURES,
    TARGET
)


ROOT = Path(__file__).resolve().parents[4]

DATA_PATH = (
    ROOT / "datasets/synthetic/trekko_trajectories.csv"
)

MODEL_DIR = ROOT / "models/navigation"
OUTPUT = ROOT / "experiments/navigation"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)


def evaluate(y, predictions):

    predictions = np.maximum(
        predictions, 0
    )

    return {
        "mae_seconds": float(
            mean_absolute_error(y, predictions)
        ),

        "mae_minutes": float(
            mean_absolute_error(y, predictions) / 60
        ),

        "rmse_minutes": float(
            np.sqrt(
                mean_squared_error(y, predictions)
            ) / 60
        ),

        "r2": float(
            r2_score(y, predictions)
        )
    }


def baseline_predict(df):

    speed = df["average_speed_mps"].clip(
        lower=0.2
    )

    return (
        df["remaining_distance_m"] / speed
    )


def main():

    df = pd.read_csv(DATA_PATH)

    df = prepare_eta_features(df)

    df = df.dropna(
        subset=FEATURES + [TARGET]
    )

    sessions = sorted(
        df["session_id"].unique()
    )

    if len(sessions) < 10:
        raise ValueError("Expected 10 sessions")

    train = df[
        df["session_id"].isin(sessions[:6])
    ]

    val = df[
        df["session_id"].isin(sessions[6:8])
    ]

    test = df[
        df["session_id"].isin(sessions[8:])
    ]

    X_train = train[FEATURES]
    y_train = train[TARGET]

    X_val = val[FEATURES]
    y_val = val[TARGET]

    X_test = test[FEATURES]
    y_test = test[TARGET]

    print("\nTREKKO AI ETA PREDICTION")
    print("=" * 55)

    print("Total records:", len(df))
    print("Training:", len(train))
    print("Validation:", len(val))
    print("Testing:", len(test))

    models = {

        "Linear Regression": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=100,
            max_depth=15,
            min_samples_leaf=5,
            random_state=42,
            n_jobs=2
        ),

        "XGBoost": XGBRegressor(
            n_estimators=250,
            max_depth=6,
            learning_rate=0.05,
            objective="reg:squarederror",
            random_state=42,
            n_jobs=2
        )
    }

    results = {}

    results["Distance-Speed Baseline"] = evaluate(
        y_val,
        baseline_predict(val)
    )

    best_model = None
    best_name = None
    best_mae = float("inf")

    for name, model in models.items():

        print(f"\nTraining {name}...")

        model.fit(X_train, y_train)

        predictions = model.predict(X_val)

        metrics = evaluate(
            y_val, predictions
        )

        results[name] = metrics

        for key, value in metrics.items():

            print(f"{key}: {value:.4f}")

        if metrics["mae_seconds"] < best_mae:

            best_mae = metrics["mae_seconds"]
            best_model = model
            best_name = name

    predictions = np.maximum(
        best_model.predict(X_test), 0
    )

    predictions = np.where(
        test["remaining_distance_m"] == 0,
        0,
        predictions
    )

    test_results = evaluate(
        y_test, predictions
    )

    baseline_results = evaluate(
        y_test,
        baseline_predict(test)
    )

    print("\nBEST ETA MODEL:", best_name)

    print("\nFINAL TEST RESULTS")

    for key, value in test_results.items():

        print(f"{key}: {value:.4f}")

    print("\nBASELINE TEST RESULTS")

    for key, value in baseline_results.items():

        print(f"{key}: {value:.4f}")

    joblib.dump(
        best_model,
        MODEL_DIR / "eta_predictor.joblib"
    )

    report = {
        "data_source": "synthetic",
        "best_model": best_name,
        "features": FEATURES,
        "validation_results": results,
        "test_results": test_results,
        "baseline_test_results": baseline_results,
        "training_sessions": sessions[:6],
        "validation_sessions": sessions[6:8],
        "testing_sessions": sessions[8:]
    }

    with open(
        OUTPUT / "eta_model_results.json", "w"
    ) as file:

        json.dump(report, file, indent=4)

    comparison = pd.DataFrame(results).T

    comparison.to_csv(
        OUTPUT / "eta_model_comparison.csv"
    )

    comparison["mae_minutes"].plot(
        kind="bar",
        figsize=(10, 6)
    )

    plt.ylabel("Mean Absolute Error (minutes)")
    plt.title("TREKKO ETA Model Comparison")
    plt.xticks(rotation=15)
    plt.tight_layout()

    plt.savefig(
        OUTPUT / "eta_model_comparison.png",
        dpi=200
    )

    plt.close()

    plt.figure(figsize=(8, 8))

    plt.scatter(
        y_test / 60,
        predictions / 60,
        alpha=0.15,
        s=5
    )

    limit = max(
        y_test.max(),
        predictions.max()
    ) / 60

    plt.plot(
        [0, limit],
        [0, limit],
        linestyle="--",
        color="red"
    )

    plt.xlabel("Actual remaining time (minutes)")
    plt.ylabel("Predicted remaining time (minutes)")
    plt.title(f"TREKKO ETA - {best_name}")
    plt.tight_layout()

    plt.savefig(
        OUTPUT / "eta_actual_vs_predicted.png",
        dpi=200
    )

    plt.close()

    print("\nETA model saved successfully.")


if __name__ == "__main__":
    main()
