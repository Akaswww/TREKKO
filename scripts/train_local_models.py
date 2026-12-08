"""Planned script; implementation pending."""

import sys
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.federated.model import TrekkoLinkModel
from app.federated.client import train_model
from app.federated.evaluation import evaluate_model
from app.federated.data_partition import (
    load_federated_data,
    encode_features
)


torch.set_num_threads(2)

MODEL_DIR = ROOT / "models/federated/local"
OUTPUT = ROOT / "experiments/federated"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)

data = load_federated_data()

clients = data["clients"]

X_test, y_test = data["test"]

EPOCHS = 20

results = []
history = []

# Load held-out records for client-specific evaluation.
raw = pd.read_csv(
    ROOT / "datasets/synthetic/trekko_telemetry.csv"
)

sessions = sorted(raw["session_id"].unique())

test_df = raw[
    raw["session_id"].isin(sessions[8:])
]

print("\nTREKKO INDEPENDENT LOCAL LEARNING")
print("=" * 55)

print("Total clients:", len(clients))
print("Epochs per client:", EPOCHS)

for index, (client_id, client) in enumerate(
    clients.items(), start=1
):

    torch.manual_seed(42)

    model = TrekkoLinkModel(input_size=10)

    X_train = client["X"]
    y_train = client["y"]

    losses = train_model(
        model,
        X_train,
        y_train,
        epochs=EPOCHS,
        batch_size=64,
        learning_rate=0.001,
        seed=42
    )

    # Evaluate every model on the same global test set.
    global_metrics = evaluate_model(
        model, X_test, y_test
    )

    # Also evaluate on the corresponding client's
    # records from held-out simulation sessions.
    local_test = test_df[
        test_df["source_node"] == client_id
    ]

    local_metrics = {}

    if (
        not local_test.empty
        and local_test["acknowledged_delivery"].nunique() == 2
    ):

        X_local, y_local = encode_features(
            local_test
        )

        local_metrics = evaluate_model(
            model, X_local, y_local
        )

    record = {
        "client_id": client_id,
        "training_samples": len(y_train),
        "training_delivery_rate": float(y_train.mean()),
        "final_training_loss": losses[-1]
    }

    record.update({
        f"global_{key}": value
        for key, value in global_metrics.items()
    })

    record.update({
        f"local_{key}": value
        for key, value in local_metrics.items()
    })

    results.append(record)

    for epoch, loss in enumerate(losses, start=1):

        history.append({
            "client_id": client_id,
            "epoch": epoch,
            "training_loss": loss
        })

    torch.save(
        model.state_dict(),
        MODEL_DIR / f"{client_id}.pt"
    )

    print(
        f"[{index:02d}/{len(clients)}] "
        f"{client_id} | "
        f"Samples: {len(y_train)} | "
        f"Accuracy: {global_metrics['accuracy']:.4f} | "
        f"AUC: {global_metrics['roc_auc']:.4f}"
    )


df = pd.DataFrame(results)

df.to_csv(
    OUTPUT / "local_client_results.csv",
    index=False
)

pd.DataFrame(history).to_csv(
    OUTPUT / "local_training_history.csv",
    index=False
)

metric_names = [
    "accuracy",
    "precision",
    "recall",
    "f1",
    "roc_auc",
    "brier_score",
    "loss"
]

average_results = {
    metric: float(df[f"global_{metric}"].mean())
    for metric in metric_names
}

local_average = {
    metric: float(df[f"local_{metric}"].mean())
    for metric in metric_names
    if f"local_{metric}" in df.columns
}

print("\nAVERAGE GLOBAL TEST RESULTS")
print("=" * 55)

for key, value in average_results.items():

    print(f"{key}: {value:.4f}")

print("\nAVERAGE CLIENT-SPECIFIC TEST RESULTS")
print("=" * 55)

for key, value in local_average.items():

    print(f"{key}: {value:.4f}")

print("\nCLIENT MODEL VARIATION")

print(
    df["global_roc_auc"].describe()
)

report = {
    "method": "local",
    "total_clients": len(clients),
    "epochs": EPOCHS,
    "test": average_results,
    "client_specific_test": local_average
}

with open(
    OUTPUT / "local_results.json", "w"
) as file:

    json.dump(report, file, indent=4)

print("\nAll local models saved successfully.")
print("Models:", MODEL_DIR)
print("Results:", OUTPUT)
