"""Planned module: radio_model. Not implemented yet."""

import math
import random


class RadioModel:

    def __init__(self, seed=42):
        self.rng = random.Random(seed)

    def get_terrain(self, x, y):

        if x < 1000:
            return "open"

        elif y < 1500:
            return "forest"

        return "ridge"

    def calculate_rssi(self, distance, terrain):

        attenuation = {
            "open": 0,
            "forest": 8,
            "ridge": 18
        }[terrain]

        rssi = (
            -40
            - 22 * math.log10(max(distance, 1))
            - attenuation
            + self.rng.gauss(0, 4)
        )

        return round(rssi, 2)

    def calculate_snr(self, rssi):

        noise_floor = -120

        return round(rssi - noise_floor, 2)

    def delivery_probability(self, rssi):

        probability = 1 / (
            1 + math.exp(-(rssi + 112) / 7)
        )

        return probability
