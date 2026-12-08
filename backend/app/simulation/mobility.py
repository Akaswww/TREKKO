"""Planned module: mobility. Not implemented yet."""

import math
import random
from dataclasses import dataclass


@dataclass
class Trekker:
    node_id: str
    x: float
    y: float
    speed: float
    heading: float
    battery: float = 100.0


class MobilitySimulator:

    def __init__(self, num_nodes=50, seed=42):
        self.rng = random.Random(seed)
        self.nodes = []

        for i in range(num_nodes):
            node = Trekker(
                node_id=f"TRK-{i+1:03d}",
                x=self.rng.uniform(0, 3000),
                y=self.rng.uniform(0, 3000),
                speed=self.rng.uniform(0.5, 1.8),
                heading=self.rng.uniform(0, 2 * math.pi)
            )

            self.nodes.append(node)

    def move(self, seconds=10):

        for node in self.nodes:

            node.heading += self.rng.uniform(-0.2, 0.2)

            node.x += (
                math.cos(node.heading)
                * node.speed * seconds
            )

            node.y += (
                math.sin(node.heading)
                * node.speed * seconds
            )

            if node.x < 0 or node.x > 3000:
                node.heading = math.pi - node.heading

            if node.y < 0 or node.y > 3000:
                node.heading = -node.heading

            node.x = max(0, min(3000, node.x))
            node.y = max(0, min(3000, node.y))

    @staticmethod
    def distance(a, b):
        return math.hypot(a.x - b.x, a.y - b.y)
