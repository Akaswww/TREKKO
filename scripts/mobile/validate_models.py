from pathlib import Path
import sys
import json
import joblib
import numpy as np
import pandas as pd
import onnxruntime as ort

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.app.ml.navigation.eta_features import prepare_eta_features
from backend.app.ml.safety.movement_features import prepare_movement_features

OUT = ROOT / "models/mobile/predictive"

registry = json.loads(
    (OUT / "registry.json").read_text()
)

telemetry = pd.read_csv(
    ROOT / "datasets/synthetic/trekko_telemetry.csv"
)

trajectories = pd.read_csv(
    ROOT / "datasets/synthetic/trekko_trajectories.csv"
)

failure = pd.read_csv(
    ROOT / "datasets/processed/network_failure.csv"
)

difficulty = pd.read_csv(
    ROOT / "datasets/synthetic/trek_difficulty.csv"
)

MODELS = {
    "link": (
        "network/link_predictor.joblib",
        lambda: telemetry
    ),
    "failure": (
        "network/failure_predictor.joblib",
        lambda: failure
    ),
    "difficulty": (
        "navigation/difficulty_predictor.joblib",
        lambda: difficulty
    ),
    "eta": (
        "navigation/eta_predictor.joblib",
        lambda: prepare_eta_features(trajectories)
    ),
    "anomaly": (
        "safety/movement_anomaly.joblib",
        lambda: prepare_movement_features(trajectories)
    )
}

report = {}

for entry in registry.values():
    entry["validated"] = False

for name, (path, load_data) in MODELS.items():

    print("\n" + "=" * 55)
    print("VALIDATING:", name.upper())

    try:
        model = joblib.load(ROOT / "models" / path)
        features = list(model.feature_names_in_)
        df = load_data()

        missing = [
            f for f in features
            if f not in df.columns
        ]

        if missing:
            raise ValueError(
                f"Missing dataset columns: {missing}"
            )

        df = df[features].dropna()

        numeric = [
            f for f in features if f != "terrain"
        ]

        df = df[
            np.isfinite(
                df[numeric].to_numpy(dtype=float)
            ).all(axis=1)
        ]

        if len(df) == 0:
            raise ValueError("No valid test rows")

        df = df.sample(
            min(1000, len(df)),
            random_state=42
        )

        session = ort.InferenceSession(
            str(OUT / f"{name}.onnx"),
            providers=["CPUExecutionProvider"]
        )

        inputs = {}

        for item in session.get_inputs():

            if item.name == "features":
                inputs[item.name] = df.to_numpy(
                    dtype=np.float32
                )

            elif item.type == "tensor(string)":
                inputs[item.name] = (
                    df[item.name]
                    .astype(str)
                    .to_numpy()
                    .reshape(-1, 1)
                )

            else:
                inputs[item.name] = (
                    df[item.name]
                    .to_numpy(dtype=np.float32)
                    .reshape(-1, 1)
                )

        outputs = session.run(None, inputs)

        if name in ["link", "failure"]:

            original = model.predict_proba(df)
            converted = outputs[1]

            error = np.abs(original - converted)
            max_error = float(error.max())

            passed = bool(
                np.isfinite(converted).all()
                and max_error <= 0.001
            )

            metrics = {
                "max_probability_error": max_error
            }

        elif name == "anomaly":

            original = model.predict(df).reshape(-1)
            converted = outputs[0].reshape(-1)

            agreement = float(
                np.mean(original == converted)
            )

            original_scores = model.decision_function(df)
            converted_scores = outputs[1].reshape(-1)

            score_error = float(
                np.max(np.abs(
                    original_scores - converted_scores
                ))
            )

            passed = bool(
                agreement >= 0.99
                and score_error <= 0.001
            )

            metrics = {
                "label_agreement": agreement,
                "max_score_error": score_error
            }

        else:

            original = model.predict(df).reshape(-1)
            converted = outputs[0].reshape(-1)

            error = np.abs(original - converted)

            passed = bool(
                np.isfinite(converted).all()
                and np.allclose(
                    original,
                    converted,
                    rtol=1e-4,
                    atol=0.01
                )
            )

            metrics = {
                "mean_absolute_error": float(error.mean()),
                "max_absolute_error": float(error.max())
            }

        report[name] = {
            "samples": len(df),
            "passed": passed,
            **metrics
        }

        registry[name]["validated"] = passed

        print("Samples:", len(df))

        for key, value in metrics.items():
            print(key, ":", value)

        print("RESULT:", "PASS" if passed else "FAIL")

    except Exception as e:

        report[name] = {
            "passed": False,
            "error": str(e)
        }

        print("FAILED:", e)

output = ROOT / "experiments/mobile"
output.mkdir(parents=True, exist_ok=True)

(output / "validation_report.json").write_text(
    json.dumps(report, indent=2)
)

(OUT / "registry.json").write_text(
    json.dumps(registry, indent=2)
)

passed_count = sum(
    r["passed"] for r in report.values()
)

print("\n" + "=" * 55)
print("VALIDATED:", passed_count, "/", len(MODELS))
print("Validation report saved.")

if passed_count != len(MODELS):
    sys.exit(1)
