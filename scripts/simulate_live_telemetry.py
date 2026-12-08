
import time
import uuid
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import httpx


ROOT = Path(__file__).resolve().parents[1]

BASE_URL = "http://127.0.0.1:8000/api/v1"

UPDATE_INTERVAL = 30

NUMBER_OF_DEVICES = 20


df = pd.read_csv(
    ROOT / "datasets/synthetic/trekko_trajectories.csv"
)

df = df[
    df["session_id"] == "NAV-104"
].copy()

devices = sorted(
    df["trekker_id"].unique()
)[:NUMBER_OF_DEVICES]

df = df[
    df["trekker_id"].isin(devices)
]

print("\nTREKKO LIVE HARDWARE SIMULATOR")
print("=" * 55)

print("Virtual devices:", len(devices))
print("GPS update interval:", UPDATE_INTERVAL)
print("Database session: DEMO-001")
print("Data source: Synthetic")
print("Press Ctrl+C to stop.")


try:

    with httpx.Client(timeout=30) as client:

        for timestamp, group in df.groupby(
            "timestamp",
            sort=True
        ):

            cycle_start = time.monotonic()

            accepted = 0
            failed = 0

            observation_time = datetime.now(
                timezone.utc
            ).isoformat()

            for _, row in group.iterrows():

                packet = {
                    "packet_id": uuid.uuid4().hex,
                    "session_id": "LIVE-001",
                    "device_id": row["trekker_id"],
                    "latitude": float(row["latitude"]),
                    "longitude": float(row["longitude"]),
                    "altitude_m": float(row["altitude_m"]),
                    "speed_mps": float(row["speed_mps"]),
                    "heading_deg": float(row["heading_deg"]),
                    "timestamp": observation_time,
                    "data_source": "synthetic"
                }

                try:

                    response = client.post(
                        f"{BASE_URL}/telemetry",
                        json=packet
                    )

                    response.raise_for_status()

                    if response.json()["stored"]:
                        accepted += 1

                except httpx.HTTPError as error:

                    failed += 1

                    print(
                        "Packet failed:",
                        row["trekker_id"],
                        error
                    )

            print(
                f"Simulation time: {timestamp}s"
                f" | Stored: {accepted}"
                f" | Failed: {failed}",
                flush=True
            )

            elapsed = (
                time.monotonic() - cycle_start
            )

            time.sleep(
                max(0, UPDATE_INTERVAL - elapsed)
            )

except KeyboardInterrupt:

    print("\nTelemetry simulation stopped.")
