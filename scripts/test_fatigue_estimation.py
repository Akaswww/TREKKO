
import sys
from pathlib import Path
from pprint import pprint

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.safety.fatigue_estimator import FatigueEstimator


OUTPUT = ROOT / "experiments/safety"
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    ROOT / "datasets/synthetic/trekko_trajectories.csv"
)

trekker = df[
    (df["session_id"] == "NAV-109")
    & (df["trekker_id"] == "TRK-001")
].sort_values("timestamp").reset_index(drop=True)

estimator = FatigueEstimator()

results = []

print("\nTREKKO FATIGUE INDICATOR")
print("=" * 50)

for fraction in [0.25, 0.50, 0.75, 0.95]:

    index = int(
        (len(trekker) - 1) * fraction
    )

    observations = trekker.iloc[:index + 1]

    result = estimator.estimate(observations)

    print("\nJourney progress:", fraction * 100, "%")

    pprint(result, sort_dicts=False)

    results.append({
        "journey_progress": fraction * 100,
        **result
    })

    print("-" * 50)


history = []

for index in range(60, len(trekker), 10):

    observations = trekker.iloc[:index + 1]

    result = estimator.estimate(observations)

    if result["fatigue_score"] is not None:

        history.append({
            "elapsed_hours": (
                observations["timestamp"].iloc[-1] / 3600
            ),
            **result
        })


pd.DataFrame(results).to_csv(
    OUTPUT / "fatigue_test_results.csv",
    index=False
)

history_df = pd.DataFrame(history)

history_df.to_csv(
    OUTPUT / "fatigue_history.csv",
    index=False
)

if not history_df.empty:

    plt.figure(figsize=(11, 5))

    plt.plot(
        history_df["elapsed_hours"],
        history_df["fatigue_score"],
        marker="o",
        markersize=3
    )

    plt.axhline(
        20, linestyle="--", label="Moderate threshold"
    )

    plt.axhline(
        40, linestyle="--", label="Elevated threshold"
    )

    plt.xlabel("Elapsed time (hours)")
    plt.ylabel("Movement fatigue indicator")
    plt.title("TREKKO - Fatigue Indicator Over Time")
    plt.ylim(0, 100)
    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()

    plt.savefig(
        OUTPUT / "fatigue_profile.png",
        dpi=200
    )

    plt.close()

print("\nResults saved:", OUTPUT)
