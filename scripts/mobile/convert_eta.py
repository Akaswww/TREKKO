from pathlib import Path
import copy
import json
import joblib
import onnx

from onnxmltools import convert_xgboost
from onnxmltools.convert.common.data_types import FloatTensorType

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "models/mobile/predictive"

original = joblib.load(
    ROOT / "models/navigation/eta_predictor.joblib"
)

features = list(original.feature_names_in_)

model = copy.deepcopy(original)

model.get_booster().feature_names = [
    f"f{i}" for i in range(len(features))
]

converted = convert_xgboost(
    model,
    initial_types=[
        ("features", FloatTensorType([None, len(features)]))
    ],
    target_opset=15
)

onnx.checker.check_model(converted)

path = OUTPUT / "eta.onnx"
onnx.save(converted, str(path))

registry_path = OUTPUT / "registry.json"
registry = json.loads(registry_path.read_text())

registry["eta"] = {
    "filename": "eta.onnx",
    "algorithm": "XGBRegressor",
    "features": features,
    "feature_count": len(features),
    "output_unit": "seconds",
    "model_source": "synthetic",
    "advisory_only": True,
    "validated": False
}

registry_path.write_text(json.dumps(registry, indent=2))

print("ETA ONNX conversion successful")
print("Feature count:", len(features))
print("Model size:", path.stat().st_size, "bytes")
print("Total registered models:", len(registry))
