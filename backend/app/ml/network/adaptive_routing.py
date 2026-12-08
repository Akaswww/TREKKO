"""Planned module: adaptive_routing. Not implemented yet."""

import math

import networkx as nx

from .link_predictor import LinkPredictor


class AdaptiveRouting:

    def __init__(self):

        self.predictor = LinkPredictor()

        self.graph = nx.DiGraph()

    def add_node(self, node_id):

        self.graph.add_node(node_id)

    def add_link(self, source, target, features):

        prediction = self.predictor.predict(**features)

        probability = prediction["delivery_probability"]

        probability = max(
            0.000001,
            min(1.0, probability)
        )

        # Convert probability into additive routing cost.
        cost = -math.log(probability)

        self.graph.add_edge(
            source,
            target,
            probability=probability,
            weight=cost
        )

        return prediction

    def calculate_reliability(self, path):

        reliability = 1.0

        for source, target in zip(path, path[1:]):

            reliability *= self.graph[source][target][
                "probability"
            ]

        return reliability

    def get_route(self, source, destination, use_ai=True):

        try:

            path = nx.shortest_path(
                self.graph,
                source=source,
                target=destination,
                weight="weight" if use_ai else None
            )

            reliability = self.calculate_reliability(path)

            return {
                "status": "ROUTE_FOUND",
                "algorithm": (
                    "AI_RELIABILITY"
                    if use_ai else "SHORTEST_HOP"
                ),
                "path": path,
                "hops": len(path) - 1,
                "estimated_reliability": round(
                    reliability, 6
                ),
                "reliability_percentage": round(
                    reliability * 100, 2
                )
            }

        except (nx.NetworkXNoPath, nx.NodeNotFound):

            return {
                "status": "NO_ROUTE",
                "path": [],
                "hops": 0,
                "estimated_reliability": None
            }

    def remove_node(self, node_id):

        if self.graph.has_node(node_id):

            self.graph.remove_node(node_id)

    def remove_link(self, source, target):

        if self.graph.has_edge(source, target):

            self.graph.remove_edge(source, target)
