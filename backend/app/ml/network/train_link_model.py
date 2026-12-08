"""Planned module: train_link_model. Not implemented yet."""

import json
from pathlib import Path

import pandas as pd
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import (
    StandardScaler,
    OneHotEncoder
)
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    brier_score_loss,
    classification_report
)

from xgboost import XGBClassifier


ROOT = Path(__file__).resolve().parents[4]

DATA_PATH = ROOT / "datasets/synthetic/trekko_telemetry.csv"

MODEL_DIR = ROOT / "models/network"
RESULT_DIR = ROOT / "experiments/network"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)

NUMERIC = [
    "distance_m",
    "relative_speed_mps",
    "battery_percent",
    "previous_rssi_dbm",
    "previous_snr_db",
    "recent_delivery_ratio",
    "history_count"
]

CATEGORICAL = ["terrain"]

FEATURES = NUMERIC + CATEGORICAL

TARGET = "acknowledged_delivery"


def build_preprocessor():

    return ColumnTransformer([
        ("numeric", StandardScaler(), NUMERIC),

        (
            "categorical",
            OneHotEncoder(
                handle_unknown="ignore",
                sparse_output=False
            ),
            CATEGORICAL
        )
    ])


def evaluate(model, X, y):

    predictions = model.predict(X)
    probabilities = model.predict_proba(X)[:, 1]

    return {
        "accuracy": float(
            accuracy_score(y, predictions)
        ),
        "precision": float(
            precision_score(y, predictions, zero_division=0)
        ),
        "recall": float(
            recall_score(y, predictions, zero_division=0)
        ),
        "f1": float(
            f1_score(y, predictions, zero_division=0)
        ),
        "roc_auc": float(
            roc_auc_score(y, probabilities)
        ),
        "brier_score": float(
            brier_score_loss(y, probabilities)
        )
    }


def main():

    df = pd.read_csv(DATA_PATH)

    df = df.dropna(
        subset=FEATURES + [TARGET, "session_id"]
    )

    sessions = sorted(df["session_id"].unique())

    if len(sessions) < 10:
        raise ValueError("Generate all 10 sessions first.")

    # Keep complete simulation sessions separate.
    train_sessions = sessions[:6]
    val_sessions = sessions[6:8]
    test_sessions = sessions[8:]

    train = df[df["session_id"].isin(train_sessions)]
    val = df[df["session_id"].isin(val_sessions)]
    test = df[df["session_id"].isin(test_sessions)]

    X_train, y_train = train[FEATURES], train[TARGET]
    X_val, y_val = val[FEATURES], val[TARGET]
    X_test, y_test = test[FEATURES], test[TARGET]

    for labels in [y_train, y_val, y_test]:
        if labels.nunique() < 2:
            raise ValueError("Each split needs both classes.")

    print("\nTREKKO AI TRAINING")
    print("=" * 50)

    print("Training:", len(train))
    print("Validation:", len(val))
    print("Testing:", len(test))

    classifiers = {

        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            random_state=42
        ),

        "Random Forest": RandomForestClassifier(
            n_estimators=150,
            max_depth=12,
            random_state=42,
            n_jobs=-1
        ),

        "XGBoost": XGBClassifier(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.05,
            eval_metric="logloss",
            random_state=42,
            n_jobs=4
        )
    }

    results = {}

    best_model = None
    best_name = None
    best_score = -1

    for name, classifier in classifiers.items():

        print(f"\nTraining {name}...")

        pipeline = Pipeline([
            ("preprocessor", build_preprocessor()),
            ("classifier", classifier)
        ])

        pipeline.fit(X_train, y_train)

        metrics = evaluate(
            pipeline, X_val, y_val
        )

        results[name] = metrics

        for key, value in metrics.items():
            print(f"{key}: {value:.4f}")

        if metrics["roc_auc"] > best_score:

            best_score = metrics["roc_auc"]
            best_model = pipeline
            best_name = name

    print("\nBEST MODEL:", best_name)

    test_results = evaluate(
        best_model, X_test, y_test
    )

    print("\nFINAL TEST RESULTS")

    for key, value in test_results.items():
        print(f"{key}: {value:.4f}")

    print(
        classification_report(
            y_test,
            best_model.predict(X_test),
            zero_division=0
        )
    )

    joblib.dump(
        best_model,
        MODEL_DIR / "link_predictor.joblib"
    )

    report = {
        "data_source": "synthetic",
        "best_model": best_name,
        "training_sessions": train_sessions,
        "validation_sessions": val_sessions,
        "testing_sessions": test_sessions,
        "validation_results": results,
        "test_results": test_results
    }

    with open(
        RESULT_DIR / "model_results.json", "w"
    ) as file:
        json.dump(report, file, indent=4)

    pd.DataFrame(results).T.to_csv(
        RESULT_DIR / "model_comparison.csv"
    )

    print("\nModel saved successfully.")


if __name__ == "__main__":
    main()
