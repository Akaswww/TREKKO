
import json
from pathlib import Path

import pandas as pd
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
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

DATA_PATH = ROOT / "datasets/processed/network_failure.csv"

MODEL_DIR = ROOT / "models/network"
RESULT_DIR = ROOT / "experiments/network"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)

NUMERIC = [
    "distance_m",
    "distance_change",
    "rssi_mean",
    "rssi_change",
    "snr_mean",
    "snr_change",
    "recent_delivery_ratio",
    "battery_percent",
    "relative_speed_mps"
]

CATEGORICAL = ["terrain"]

FEATURES = NUMERIC + CATEGORICAL

TARGET = "failure_risk"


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
        "accuracy": float(accuracy_score(y, predictions)),
        "precision": float(
            precision_score(y, predictions, zero_division=0)
        ),
        "recall": float(
            recall_score(y, predictions, zero_division=0)
        ),
        "f1": float(
            f1_score(y, predictions, zero_division=0)
        ),
        "roc_auc": float(roc_auc_score(y, probabilities)),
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
        raise ValueError(
            "Failure dataset needs all 10 simulation sessions."
        )

    train = df[df["session_id"].isin(sessions[:6])]
    val = df[df["session_id"].isin(sessions[6:8])]
    test = df[df["session_id"].isin(sessions[8:])]

    X_train, y_train = train[FEATURES], train[TARGET]
    X_val, y_val = val[FEATURES], val[TARGET]
    X_test, y_test = test[FEATURES], test[TARGET]

    for name, labels in [
        ("Training", y_train),
        ("Validation", y_val),
        ("Testing", y_test)
    ]:
        if labels.nunique() < 2:
            raise ValueError(
                f"{name} split requires both classes."
            )

    print("\nTREKKO NETWORK FAILURE AI")
    print("=" * 50)

    print("Total records:", len(df))
    print("Training:", len(train))
    print("Validation:", len(val))
    print("Testing:", len(test))

    print("\nTarget distribution:")
    print(df[TARGET].value_counts())

    classifiers = {
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            random_state=42
        ),

        "Random Forest": RandomForestClassifier(
            n_estimators=150,
            max_depth=8,
            random_state=42,
            n_jobs=-1
        ),

        "XGBoost": XGBClassifier(
            n_estimators=150,
            max_depth=4,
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

        metrics = evaluate(pipeline, X_val, y_val)

        results[name] = metrics

        for key, value in metrics.items():
            print(f"{key}: {value:.4f}")

        if metrics["roc_auc"] > best_score:

            best_score = metrics["roc_auc"]
            best_model = pipeline
            best_name = name

    test_results = evaluate(
        best_model, X_test, y_test
    )

    print("\nBEST FAILURE MODEL:", best_name)

    print("\nFINAL TEST RESULTS")

    for key, value in test_results.items():
        print(f"{key}: {value:.4f}")

    print("\nClassification Report:")

    print(classification_report(
        y_test,
        best_model.predict(X_test),
        zero_division=0
    ))

    joblib.dump(
        best_model,
        MODEL_DIR / "failure_predictor.joblib"
    )

    report = {
        "data_source": "synthetic",
        "best_model": best_name,
        "validation_results": results,
        "test_results": test_results,
        "training_sessions": sessions[:6],
        "validation_sessions": sessions[6:8],
        "testing_sessions": sessions[8:]
    }

    with open(
        RESULT_DIR / "failure_model_results.json", "w"
    ) as file:
        json.dump(report, file, indent=4)

    pd.DataFrame(results).T.to_csv(
        RESULT_DIR / "failure_model_comparison.csv"
    )

    print("\nFailure prediction model saved successfully.")


if __name__ == "__main__":
    main()
