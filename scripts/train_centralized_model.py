
import sys
import json
from pathlib import Path

import torch
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.federated.model import TrekkoLinkModel
from app.federated.client import train_model
from app.federated.evaluation import evaluate_model
from app.federated.data_partition import load_federated_data


torch.manual_seed(42)
torch.set_num_threads(2)

MODEL_DIR = ROOT / "models/federated"
OUTPUT = ROOT / "experiments/federated"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)

data = load_federated_data()

X_train, y_train = data["centralized"]
X_val, y_val = data["validation"]
X_test, y_test = data["test"]

model = TrekkoLinkModel(input_size=10)

EPOCHS = 20

history = []

print("\nTREKKO CENTRALIZED LEARNING")
print("=" * 50)

print("Training samples:", len(y_train))

# Train continuously with a single optimizer.
losses = train_model(
    model,
    X_train,
    y_train,
    epochs=EPOCHS,
    batch_size=64,
    learning_rate=0.001
)

for epoch, loss in enumerate(losses, start=1):

    history.append({
        "epoch": epoch,
        "training_loss": loss
    })

    print(
        f"Epoch {epoch:02d}/{EPOCHS} | "
        f"Loss: {loss:.4f}"
    )

validation = evaluate_model(
    model, X_val, y_val
)

results = evaluate_model(
    model, X_test, y_test
)

print("\nFINAL TEST RESULTS")
print("=" * 50)

for key, value in results.items():

    print(f"{key}: {value:.4f}")

torch.save(
    model.state_dict(),
    MODEL_DIR / "centralized_model.pt"
)

with open(
    OUTPUT / "centralized_results.json", "w"
) as file:

    json.dump({
        "method": "centralized",
        "epochs": EPOCHS,
        "validation": validation,
        "test": results
    }, file, indent=4)

pd.DataFrame(history).to_csv(
    OUTPUT / "centralized_history.csv",
    index=False
)

print("\nCentralized model saved successfully.")
