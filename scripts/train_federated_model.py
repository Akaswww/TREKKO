
import sys
import json
from pathlib import Path

import torch
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.federated.server import TrekkoFederatedServer

from app.federated.evaluation import evaluate_model

from app.federated.data_partition import load_federated_data


torch.manual_seed(42)
torch.set_num_threads(2)

MODEL_DIR = ROOT / "models/federated"

OUTPUT = ROOT / "experiments/federated"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)

data = load_federated_data()

X_test, y_test = data["test"]

ROUNDS = 10
LOCAL_EPOCHS = 2

print("\nTREKKO FEDERATED LEARNING")
print("=" * 55)

print("Communication rounds:", ROUNDS)
print("Local epochs per round:", LOCAL_EPOCHS)

server = TrekkoFederatedServer(
    client_data=data["clients"],
    validation_data=data["validation"],
    rounds=ROUNDS,
    local_epochs=LOCAL_EPOCHS
)

model = server.train()

results = evaluate_model(
    model,
    X_test,
    y_test
)

print("\nFINAL FEDERATED TEST RESULTS")
print("=" * 55)

for key, value in results.items():

    print(f"{key}: {value:.4f}")

communication_mb = (
    server.total_communication_bytes
    / (1024 ** 2)
)

print("\nCOMMUNICATION SUMMARY")
print("=" * 55)

print("Clients:", len(server.clients))
print("Rounds:", ROUNDS)

print(
    "Total estimated model payload:",
    round(communication_mb, 4),
    "MiB"
)

torch.save(
    model.state_dict(),
    MODEL_DIR / "federated_global_model.pt"
)

report = {
    "method": "federated",
    "algorithm": "Flower FedAvg",
    "execution": "in_process_simulation",
    "clients": len(server.clients),
    "rounds": ROUNDS,
    "local_epochs": LOCAL_EPOCHS,
    "communication_bytes": (
        server.total_communication_bytes
    ),
    "communication_mib": communication_mb,
    "test": results
}

with open(
    OUTPUT / "federated_results.json", "w"
) as file:

    json.dump(report, file, indent=4)

history = pd.DataFrame(
    server.history
)

history.to_csv(
    OUTPUT / "federated_history.csv",
    index=False
)

plt.figure(figsize=(9, 5))

plt.plot(
    history["round"],
    history["training_loss"],
    marker="o"
)

plt.xlabel("Federated Round")
plt.ylabel("Weighted Local Training Loss")
plt.title("TREKKO Federated Learning Loss")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT / "federated_loss.png",
    dpi=200
)

plt.close()

plt.figure(figsize=(9, 5))

plt.plot(
    history["round"],
    history["roc_auc"],
    marker="o"
)

plt.xlabel("Federated Round")
plt.ylabel("Validation ROC-AUC")
plt.title("TREKKO Global Model Performance")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT / "federated_auc.png",
    dpi=200
)

plt.close()

print("\nFederated global model saved successfully.")
print("Results:", OUTPUT)
