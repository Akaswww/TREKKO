
import json
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "experiments/federated"

methods = {
    "Local": "local_results.json",
    "Centralized": "centralized_results.json",
    "Federated": "federated_results.json"
}

results = {}

for method, filename in methods.items():

    with open(OUTPUT / filename) as file:

        report = json.load(file)

    results[method] = report["test"]


df = pd.DataFrame(results).T

print("\nTREKKO LEARNING METHODS COMPARISON")
print("=" * 60)

print(df.round(4).to_string())

df.to_csv(
    OUTPUT / "learning_comparison.csv"
)

metrics = [
    "accuracy",
    "precision",
    "recall",
    "f1",
    "roc_auc"
]

df[metrics].plot(
    kind="bar",
    figsize=(13, 7),
    color=["#2980b9", "#27ae60", "#e67e22",
           "#8e44ad", "#16a085"]
)

plt.title("TREKKO - Learning Methods Comparison")
plt.ylabel("Performance Score")
plt.xlabel("Learning Method")
plt.ylim(0, 1)
plt.xticks(rotation=0)
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "learning_comparison.png",
    dpi=200
)

plt.close()


df[["loss", "brier_score"]].plot(
    kind="bar",
    figsize=(10, 6)
)

plt.title("TREKKO - Prediction Error Comparison")
plt.ylabel("Error (Lower is Better)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    OUTPUT / "learning_error_comparison.png",
    dpi=200
)

plt.close()


print("\nFEDERATED VS LOCAL IMPROVEMENT")

for metric in metrics:

    improvement = (
        df.loc["Federated", metric]
        - df.loc["Local", metric]
    ) * 100

    print(
        f"{metric}: "
        f"{improvement:+.2f} percentage points"
    )

print("\nComparison files saved:", OUTPUT)
