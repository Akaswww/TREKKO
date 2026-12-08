
from pathlib import Path
import json
import joblib
import onnx
import numpy as np

from skl2onnx import convert_sklearn
from skl2onnx import update_registered_converter
from skl2onnx.common.data_types import (
    FloatTensorType,
    StringTensorType
)
from skl2onnx.common.shape_calculator import (
    calculate_linear_classifier_output_shapes,
    calculate_linear_regressor_output_shapes
)

from onnxmltools.convert.xgboost.operator_converters.XGBoost import (
    convert_xgboost
)

from xgboost import XGBClassifier, XGBRegressor

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "models/mobile/predictive"
OUTPUT.mkdir(parents=True, exist_ok=True)

update_registered_converter(
    XGBClassifier,
    "XGBoostClassifier",
    calculate_linear_classifier_output_shapes,
    convert_xgboost,
    options={
        "nocl": [True, False],
        "zipmap": [True, False, "columns"]
    }
)

update_registered_converter(
    XGBRegressor,
    "XGBoostRegressor",
    calculate_linear_regressor_output_shapes,
    convert_xgboost
)

MODELS = {
    "link": "network/link_predictor.joblib",
    "failure": "network/failure_predictor.joblib",
    "difficulty": "navigation/difficulty_predictor.joblib",
    "eta": "navigation/eta_predictor.joblib",
    "anomaly": "safety/movement_anomaly.joblib"
}

registry = {}

for name, relative_path in MODELS.items():

    print("\nConverting:", name)

    try:
        model = joblib.load(
            ROOT / "models" / relative_path
        )

        features = list(model.feature_names_in_)

        if hasattr(model, "named_steps"):
            inputs = [
                (
                    f,
                    StringTensorType([None, 1])
                    if f == "terrain"
                    else FloatTensorType([None, 1])
                )
                for f in features
            ]

            classifier = model.named_steps["classifier"]

            options = {
                id(classifier): {"zipmap": False}
            }

        else:
            inputs = [
                ("features", FloatTensorType(
                    [None, len(features)]
                ))
            ]
            options = None

        converted = convert_sklearn(
            model,
            initial_types=inputs,
            target_opset={
                "": 17,
                "ai.onnx.ml": 3
            },
            options=options
        )

        onnx.checker.check_model(converted)

        path = OUTPUT / f"{name}.onnx"
        onnx.save(converted, str(path))

        registry[name] = {
            "filename": path.name,
            "algorithm": type(model).__name__,
            "features": features,
            "feature_count": len(features),
            "model_source": "synthetic",
            "advisory_only": True,
            "validated": False
        }

        print("EXPORTED:", path.name)
        print("SIZE:", path.stat().st_size, "bytes")

    except Exception as error:
        print("FAILED:", name)
        print(type(error).__name__, str(error))

with open(OUTPUT / "registry.json", "w") as f:
    json.dump(registry, f, indent=2)

print("\n" + "=" * 50)
print("Exported:", len(registry), "/", len(MODELS))
print("Registry saved.")
