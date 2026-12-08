
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.federated.data_partition import load_federated_data


data = load_federated_data()

clients = data["clients"]

OUTPUT = ROOT / "datasets/processed/federated"

OUTPUT.mkdir(parents=True, exist_ok=True)

summary = []

print("\nTREKKO FEDERATED DATA PARTITION")
print("=" * 50)

for node_id, client in clients.items():

    X = client["X"]
    y = client["y"]

    np.savez_compressed(
        OUTPUT / f"{node_id}.npz",
        X=X,
        y=y
    )

    summary.append({
        "client_id": node_id,
        "samples": len(y),
        "successful_deliveries": int(y.sum()),
        "delivery_rate": float(y.mean())
    })

    print(
        f"{node_id}: "
        f"{len(y)} samples | "
        f"Delivery rate: {y.mean() * 100:.2f}%"
    )

for name in ["validation", "test"]:

    X, y = data[name]

    np.savez_compressed(
        OUTPUT / f"{name}.npz",
        X=X,
        y=y
    )

pd.DataFrame(summary).to_csv(
    OUTPUT / "client_summary.csv",
    index=False
)

print("\nFINAL SUMMARY")
print("=" * 50)

print("Total clients:", len(clients))

print(
    "Total training records:",
    sum(len(c["y"]) for c in clients.values())
)

print(
    "Validation records:",
    len(data["validation"][1])
)

print(
    "Testing records:",
    len(data["test"][1])
)

print("Input features: 10")

print("\nData saved:", OUTPUT)
