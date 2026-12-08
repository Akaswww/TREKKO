"""Planned module: digital_twin. Not implemented yet."""

import random

from .mobility import MobilitySimulator
from .radio_model import RadioModel
from .packet_simulator import PacketSimulator
from .telemetry_generator import TelemetryGenerator


class TrekkoDigitalTwin:

    def __init__(self, num_nodes=50, seed=42):

        if num_nodes < 2:
            raise ValueError("At least two nodes required")

        self.rng = random.Random(seed)

        self.mobility = MobilitySimulator(
            num_nodes=num_nodes,
            seed=seed
        )

        self.radio = RadioModel(seed=seed + 1)

        self.packets = PacketSimulator(seed=seed + 2)

        self.telemetry = TelemetryGenerator()

        self.time = 0
        self.session_id = f"SIM-{seed}"

    def simulate_step(self, attempts=50):

        self.mobility.move(seconds=10)

        self.time += 10

        records = []

        for _ in range(attempts):

            source = self.rng.choice(
                self.mobility.nodes
            )

            neighbors = [
                node
                for node in self.mobility.nodes
                if node.node_id != source.node_id
                and self.mobility.distance(
                    source, node
                ) <= 2000
            ]

            if not neighbors:
                continue

            target = self.rng.choice(neighbors)

            distance = self.mobility.distance(
                source, target
            )

            terrain = self.radio.get_terrain(
                (source.x + target.x) / 2,
                (source.y + target.y) / 2
            )

            features = self.telemetry.get_features(
                source.node_id,
                target.node_id
            )

            rssi = self.radio.calculate_rssi(
                distance, terrain
            )

            snr = self.radio.calculate_snr(rssi)

            probability = (
                self.radio.delivery_probability(rssi)
            )

            if source.battery <= 0:
                continue

            result = self.packets.transmit(
                source.node_id,
                target.node_id,
                probability
            )

            record = {
                "session_id": self.session_id,
                "timestamp": self.time,
                "distance_m": round(distance, 2),
                "terrain": terrain,
                "relative_speed_mps": round(
                    abs(source.speed - target.speed), 3
                ),
                "battery_percent": round(
                    source.battery, 3
                ),
                **features,
                **result
            }

            records.append(record)

            self.telemetry.update(
                source.node_id,
                target.node_id,
                rssi,
                snr,
                result["acknowledged_delivery"]
            )

            source.battery = max(
                0, source.battery - 0.005
            )

        return records

    def generate_dataset(self, samples=10000):

        records = []

        while len(records) < samples:

            batch = self.simulate_step()

            if not batch:
                raise RuntimeError(
                    "No available transmission attempts"
                )

            records.extend(batch)

        return records[:samples]
