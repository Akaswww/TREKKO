"""Planned script; implementation pending."""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.simulation.digital_twin import TrekkoDigitalTwin


def main():

    all_records = []

    print("\nTREKKO DIGITAL TWIN")
    print("=" * 45)

    for seed in range(42, 52):

        twin = TrekkoDigitalTwin(
            num_nodes=50,
            seed=seed
        )

        records = twin.generate_dataset(
            samples=10000
        )

        all_records.extend(records)

        print(
            f"Session SIM-{seed}: "
            f"{len(records):,} records generated"
        )

    df = pd.DataFrame(all_records)

    output = (
        ROOT / "datasets" / "synthetic"
        / "trekko_telemetry.csv"
    )

    output.parent.mkdir(
        parents=True, exist_ok=True
    )

    df.to_csv(output, index=False)

    print("\nDATASET SUMMARY")
    print("=" * 45)

    print("Total records:", len(df))

    print("Total sessions:", df["session_id"].nunique())

    print(
        "Successful deliveries:",
        df["acknowledged_delivery"].sum()
    )

    print(
        "Delivery rate:",
        round(
            df["acknowledged_delivery"].mean() * 100,
            2
        ),
        "%"
    )

    print("\nDelivery rate by terrain:")

    print(
        df.groupby("terrain")[
            "acknowledged_delivery"
        ].agg(["count", "mean"])
    )

    print("\nDataset saved:", output)


if __name__ == "__main__":
    main()
