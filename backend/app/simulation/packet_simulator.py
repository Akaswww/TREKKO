"""Planned module: packet_simulator. Not implemented yet."""

import random


class PacketSimulator:

    def __init__(self, seed=42):
        self.rng = random.Random(seed)
        self.packet_id = 0

    def transmit(
        self,
        source,
        destination,
        probability
    ):

        self.packet_id += 1

        received = (
            self.rng.random() < probability
        )

        ack_received = (
            received
            and self.rng.random() < probability
        )

        return {
            "packet_id": self.packet_id,
            "source_node": source,
            "target_node": destination,
            "packet_received": int(received),
            "acknowledged_delivery": int(ack_received)
        }
