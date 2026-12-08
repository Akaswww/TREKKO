from pathlib import Path
import copy
import json
import joblib
import numpy as np
import pandas as pd
import onnx
import onnxruntime as ort

from onnxmltools import convert_xgboost
from onnxmltools.convert.common.data_types import FloatTensorType

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "models/mobile/predictive"

model = joblib.load(
    ROOT / "models/network/link_predictor.joblib"
)

preprocessor = model.named_steps["preprocessor"]
classifier = model.named_steps["classifier"]

scaler = preprocessor.named_transformers_["numeric"]
encoder = preprocessor.named_transformers_["categorical"]

numeric_features = list(scaler.feature_names_in_)
categories = encoder.categories_[0].tolist()

metadata = {
    "numeric_features": numeric_features,
    "mean": scaler.mean_.tolist(),
    "scale": scaler.scale_.tolist(),
    "categorical_feature": "terrain",
    "categories": categories,
    "transformed_features": len(numeric_features) + len(categories),
    "handle_unknown": "ignore"
}

temporary = copy.deepcopy(classifier)

temporary.get_booster().feature_names = [
    f"f{i}"
    for i in range(metadata["transformed_features"])
]

converted = convert_xgboost(
    temporary,
    initial_types=[
        ("features", FloatTensorType([
            None,
            metadata["transformed_features"]
        ]))
    ],
    target_opset=15
)

onnx.checker.check_model(converted)

# Validate before replacing the existing model.

df = pd.read_csv(
    ROOT / "datasets/synthetic/trekko_telemetry.csv"
)

df = df[list(model.feature_names_in_)].dropna()
df = df.sample(min(1000, len(df)), random_state=42)

numeric = df[numeric_features].to_numpy(dtype=np.float64)

scaled = (
    numeric - np.asarray(metadata["mean"])
) / np.asarray(metadata["scale"])

encoded = np.column_stack([
    (df["terrain"].to_numpy() == category).astype(float)
    for category in categories
])

X = np.concatenate(
    [scaled, encoded],
    axis=1
).astype(np.float32)

session = ort.InferenceSession(
    converted.SerializeToString(),
    providers=["CPUExecutionProvider"]
)

original = model.predict_proba(df)
mobile = session.run(None, {"features": X})[1]

error = np.abs(original - mobile)

max_error = float(error.max())
agreement = float(
    np.mean(
        original.argmax(axis=1)
        == mobile.argmax(axis=1)
    )
)

print("\nTREKKO CORRECTED LINK MODEL")
print("=" * 55)
print("Samples:", len(df))
print("Numeric features:", numeric_features)
print("Terrain categories:", categories)
print("Transformed shape:", X.shape)
print("Mean error:", error.mean())
print("Maximum error:", max_error)
print("Label agreement:", agreement)

passed = bool(
    np.isfinite(mobile).all()
    and max_error <= 0.001
    and agreement >= 0.99
)

if not passed:
    raise RuntimeError(
        "Validation failed. Existing model preserved."
    )

onnx.save(converted, str(OUT / "link.onnx"))

(OUT / "link_preprocessing.json").write_text(
    json.dumps(metadata, indent=2)
)

registry_path = OUT / "registry.json"
registry = json.loads(registry_path.read_text())

registry["link"].update({
    "validated": True,
    "preprocessing": "external",
    "preprocessing_file": "link_preprocessing.json",
    "onnx_input_features": metadata["transformed_features"],
    "max_probability_error": max_error,
    "label_agreement": agreement
})

registry_path.write_text(
    json.dumps(registry, indent=2)
)

print("\nVALIDATION PASSED")
print("Corrected link model saved.")
