
import math

import networkx as nx

from .link_predictor import LinkPredictor
from .failure_predictor import FailurePredictor


class ProactiveRouting:

    def __init__(self, risk_weight=0.5):

        if risk_weight < 0:
            raise ValueError("Risk weight must be non-negative")

        self.link_predictor = LinkPredictor()
        self.failure_predictor = FailurePredictor()

        self.graph = nx.DiGraph()

        self.risk_weight = risk_weight

    def add_link(
        self,
        source,
        target,
        link_features,
        failure_features=None
    ):

        link = self.link_predictor.predict(
            **link_features
        )

        reliability = link["delivery_probability"]

        failure_risk = None

        if failure_features is not None:

            failure = self.failure_predictor.predict(
                **failure_features
            )

            failure_risk = failure[
                "failure_probability"
            ]

        # Immediate reliability cost.
        base_cost = -math.log(
            max(reliability, 0.000001)
        )

        # Additional penalty for predicted deterioration.
        risk_penalty = 0.0

        if failure_risk is not None:

            risk_penalty = (
                self.risk_weight * failure_risk
            )

        combined_cost = base_cost + risk_penalty

        self.graph.add_edge(
            source,
            target,
            reliability=reliability,
            failure_risk=failure_risk,
            base_cost=base_cost,
            proactive_cost=combined_cost
        )

        return {
            "source": source,
            "target": target,
            "reliability": reliability,
            "failure_risk": failure_risk,
            "routing_cost": combined_cost
        }

    def get_route(
        self,
        source,
        destination,
        proactive=True
    ):

        weight = (
            "proactive_cost"
            if proactive else "base_cost"
        )

        try:

            path = nx.shortest_path(
                self.graph,
                source=source,
                target=destination,
                weight=weight
            )

            reliability = 1.0
            risks = []
            total_cost = 0.0
            unknown_risk_links = 0

            for a, b in zip(path, path[1:]):

                edge = self.graph[a][b]

                reliability *= edge["reliability"]

                total_cost += edge[weight]

                if edge["failure_risk"] is not None:

                    risks.append(
                        edge["failure_risk"]
                    )

                else:
                    unknown_risk_links += 1

            return {
                "status": "ROUTE_FOUND",
                "path": path,
                "hops": len(path) - 1,
                "estimated_reliability": round(
                    reliability, 4
                ),
                "maximum_known_link_failure_risk": (
                    round(max(risks), 4)
                    if risks else None
                ),
                "unknown_risk_links": unknown_risk_links,
                "routing_cost": round(total_cost, 4),
                "proactive": proactive
            }

        except (
            nx.NetworkXNoPath,
            nx.NodeNotFound
        ):

            return {
                "status": "NO_ROUTE",
                "path": []
            }

    def remove_node(self, node_id):

        if self.graph.has_node(node_id):
            self.graph.remove_node(node_id)
