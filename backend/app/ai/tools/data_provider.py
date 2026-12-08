
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]


class TrekkoDataProvider:

    def __init__(self, session_id="NAV-109"):

        self.session_id = session_id

        df = pd.read_csv(
            ROOT / "datasets/synthetic/trekko_trajectories.csv"
        )

        self.data = df[
            df["session_id"] == session_id
        ].copy()

        if self.data.empty:
            raise ValueError("Session not found")

        self.current_time = 7200

    def set_time(self, timestamp):

        if timestamp < 0:
            raise ValueError("Invalid timestamp")

        self.current_time = timestamp

    def get_history(self, trekker_id):

        history = self.data[
            (self.data["trekker_id"] == trekker_id)
            & (self.data["timestamp"] <= self.current_time)
        ].sort_values("timestamp").copy()

        if history.empty:
            raise ValueError("Trekker data unavailable")

        return history

    def get_latest(self, trekker_id):

        return self.get_history(
            trekker_id
        ).iloc[-1]

    def get_group_observations(self):

        return self.data[
            self.data["timestamp"] <= self.current_time
        ].copy()
