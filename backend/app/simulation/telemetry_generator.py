"""Planned module: telemetry_generator. Not implemented yet."""

from collections import deque


class TelemetryGenerator:

    def __init__(self):
        self.history = {}

    def get_history(self, source, target):

        key = (source, target)

        if key not in self.history:
            self.history[key] = {
                "rssi": -115.0,
                "snr": -5.0,
                "outcomes": deque(maxlen=20)
            }

        return self.history[key]

    def get_features(self, source, target):

        history = self.get_history(source, target)

        outcomes = history["outcomes"]

        return {
            "previous_rssi_dbm": history["rssi"],
            "previous_snr_db": history["snr"],
            "recent_delivery_ratio": (
                sum(outcomes) / len(outcomes)
                if outcomes else 0.5
            ),
            "history_count": len(outcomes)
        }

    def update(
        self, source, target,
        rssi, snr, acknowledged
    ):

        history = self.get_history(source, target)

        if acknowledged:
            history["rssi"] = rssi
            history["snr"] = snr

        history["outcomes"].append(acknowledged)
