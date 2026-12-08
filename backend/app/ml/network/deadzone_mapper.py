
import math

import numpy as np
import pandas as pd

from .link_predictor import LinkPredictor
from ...simulation.radio_model import RadioModel


class DeadZoneMapper:

    def __init__(self):

        self.predictor = LinkPredictor()
        self.radio = RadioModel()

    def generate_map(
        self,
        source_x=1500,
        source_y=1500,
        battery_percent=95,
        grid_size=60
    ):

        if grid_size < 2:
            raise ValueError("Grid size must be at least 2")

        x_values = np.linspace(0, 3000, grid_size)
        y_values = np.linspace(0, 3000, grid_size)

        points = []
        features = []

        for y in y_values:

            for x in x_values:

                distance = math.hypot(
                    x - source_x,
                    y - source_y
                )

                terrain = self.radio.get_terrain(
                    (source_x + x) / 2,
                    (source_y + y) / 2
                )

                points.append({
                    "x": float(x),
                    "y": float(y),
                    "distance_m": distance,
                    "terrain": terrain
                })

                # Cold-start prediction:
                # no previous observations at this location.
                features.append({
                    "distance_m": distance,
                    "terrain": terrain,
                    "relative_speed_mps": 0.0,
                    "battery_percent": battery_percent,
                    "previous_rssi_dbm": -115.0,
                    "previous_snr_db": -5.0,
                    "recent_delivery_ratio": 0.5,
                    "history_count": 0
                })

        probabilities = (
            self.predictor.model.predict_proba(
                pd.DataFrame(features)
            )[:, 1]
        )

        result = pd.DataFrame(points)

        result["delivery_probability"] = probabilities

        result["coverage_percentage"] = (
            probabilities * 100
        )

        result["coverage_status"] = np.select(
            [
                probabilities >= 0.75,
                probabilities >= 0.40
            ],
            [
                "STRONG",
                "MODERATE"
            ],
            default="WEAK"
        )

        # The training simulator considered candidate
        # links only within 2000 metres.
        outside = result["distance_m"] > 2000

        result.loc[
            outside, "coverage_status"
        ] = "UNKNOWN"

        result.loc[
            outside,
            ["delivery_probability", "coverage_percentage"]
        ] = np.nan

        return result
