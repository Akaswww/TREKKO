from pathlib import Path
import copy
import joblib
import pandas as pd
import numpy as np
import onnxruntime as ort

from onnxmltools import convert_xgboost
from onnxmltools.convert.common.data_types import FloatTensorType

ROOT = Path(__file__).resolve().parents[2]

model = joblib.load(
    ROOT / "models/network/link_predictor.joblib"
)

features = list(model.feature_names_in_)

df = pd.read_csv(
    ROOT / "datasets/synthetic/trekko_telemetry.csv"
)

df = df[features].dropna()
df = df.sample(min(1000, len(df)), random_state=42)

preprocessor = model.named_steps["preprocessor"]
classifier = model.named_steps["classifier"]

X = preprocessor.transform(df)
X = np.asarray(X, dtype=np.float32)

original = model.predict_proba(df)
classifier_output = classifier.predict_proba(X)

print("TREKKO LINK MODEL DIAGNOSTICS")
print("=" * 55)

print("Raw feature count:", len(features))
print("Transformed feature count:", X.shape[1])

print(
    "Python preprocessing difference:",
    np.max(np.abs(original - classifier_output))
)

temporary = copy.deepcopy(classifier)

temporary.get_booster().feature_names = [
    f"f{i}" for i in range(X.shape[1])
]

converted = convert_xgboost(
    temporary,
    initial_types=[
        ("features", FloatTensorType([None, X.shape[1]]))
    ],
    target_opset=15
)

session = ort.InferenceSession(
    converted.SerializeToString(),
    providers=["CPUExecutionProvider"]
)

outputs = session.run(None, {"features": X})

print("\nONNX OUTPUTS:")

for item, value in zip(session.get_outputs(), outputs):
    print(item.name, type(value), np.shape(value))

probabilities = np.asarray(outputs[1])

if probabilities.shape != classifier_output.shape:
    raise ValueError("Unexpected probability output shape")

error = np.abs(classifier_output - probabilities)

print("\nCLASSIFIER-ONLY COMPARISON")
print("Mean error:", error.mean())
print("Maximum error:", error.max())
print("99th percentile:", np.percentile(error, 99))

print(
    "Rows exceeding tolerance:",
    np.sum(error.max(axis=1) > 0.001)
)

print(
    "Label agreement:",
    np.mean(
        classifier_output.argmax(axis=1)
        == probabilities.argmax(axis=1)
    )
)

print("\nDIAGNOSTIC RESULT:")

if error.max() <= 0.001:
    print("Classifier conversion passed.")
    print("Investigate preprocessing conversion.")
else:
    print("Classifier conversion mismatch detected.")
    print("Investigate XGBoost converter behavior.")
