
import sys
import math
import random
from pathlib import Path
from collections import defaultdict, deque

import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.simulation.digital_twin import TrekkoDigitalTwin
from app.ml.network.proactive_routing import ProactiveRouting


twin = TrekkoDigitalTwin(
    num_nodes=50,
    seed=120
)

routing = ProactiveRouting(risk_weight=0.5)

rng = random.Random(500)

history = defaultdict(lambda: deque(maxlen=5))

OUTPUT = ROOT / "experiments/network"
OUTPUT.mkdir(parents=True, exist_ok=True)

TOTAL_TESTS = 500
MAX_DISTANCE = 2000


def update_history(records):

    for record in records:

        key = (
            record["source_node"],
            record["target_node"]
        )

        history[key].append(record)


def failure_features(source, target):

    records = list(history[(source, target)])

    if len(records) < 5:
        return None

    df = pd.DataFrame(records)

    delivery = df["acknowledged_delivery"].mean()

    # Match the failure model's training eligibility.
    if delivery < 0.4:
        return None

    latest = df.iloc[-1]

    return {
        "distance_m": latest["distance_m"],
        "terrain": latest["terrain"],

        "distance_change": (
            df["distance_m"].iloc[-1]
            - df["distance_m"].iloc[0]
        ),

        "rssi_mean": df["previous_rssi_dbm"].mean(),

        "rssi_change": (
            df["previous_rssi_dbm"].iloc[-1]
            - df["previous_rssi_dbm"].iloc[0]
        ),

        "snr_mean": df["previous_snr_db"].mean(),

        "snr_change": (
            df["previous_snr_db"].iloc[-1]
            - df["previous_snr_db"].iloc[0]
        ),

        "recent_delivery_ratio": delivery,
        "battery_percent": latest["battery_percent"],
        "relative_speed_mps": latest["relative_speed_mps"]
    }


def build_network():

    routing.graph.clear()

    nodes = twin.mobility.nodes

    candidates = []
    link_inputs = []

    failure_candidates = []
    failure_inputs = []

    for node in nodes:

        if node.battery >= 5:
            routing.graph.add_node(node.node_id)

    for a in nodes:

        for b in nodes:

            if a.node_id == b.node_id:
                continue

            if min(a.battery, b.battery) < 5:
                continue

            distance = twin.mobility.distance(a, b)

            if distance > MAX_DISTANCE:
                continue

            terrain = twin.radio.get_terrain(
                (a.x + b.x) / 2,
                (a.y + b.y) / 2
            )

            key = (a.node_id, b.node_id)

            features = {
                "distance_m": distance,
                "terrain": terrain,
                "relative_speed_mps": abs(
                    a.speed - b.speed
                ),
                "battery_percent": a.battery,
                **twin.telemetry.get_features(*key)
            }

            candidates.append(key)
            link_inputs.append(features)

            risk_features = failure_features(*key)

            if risk_features is not None:

                failure_candidates.append(key)
                failure_inputs.append(risk_features)

    if not candidates:
        return

    probabilities = (
        routing.link_predictor.model.predict_proba(
            pd.DataFrame(link_inputs)
        )[:, 1]
    )

    risks = {}

    if failure_inputs:

        risk_probabilities = (
            routing.failure_predictor.model.predict_proba(
                pd.DataFrame(failure_inputs)
            )[:, 1]
        )

        risks = dict(zip(
            failure_candidates,
            risk_probabilities
        ))

    for key, probability in zip(
        candidates, probabilities
    ):

        probability = float(probability)

        base_cost = -math.log(
            max(probability, 0.000001)
        )

        risk = risks.get(key)

        # Unknown risk is not treated as zero.
        penalty_risk = (
            float(risk) if risk is not None else 0.5
        )

        routing.graph.add_edge(
            *key,
            reliability=probability,
            failure_risk=(
                float(risk) if risk is not None else None
            ),
            base_cost=base_cost,
            proactive_cost=(
                base_cost
                + routing.risk_weight * penalty_risk
            )
        )


def get_path(source, destination, weight=None):

    try:

        return nx.shortest_path(
            routing.graph,
            source=source,
            target=destination,
            weight=weight
        )

    except (
        nx.NetworkXNoPath,
        nx.NodeNotFound
    ):

        return []


def generate_outcomes():

    nodes = {
        n.node_id: n
        for n in twin.mobility.nodes
    }

    outcomes = {}

    for a, b in routing.graph.edges:

        source = nodes[a]
        target = nodes[b]

        distance = twin.mobility.distance(
            source, target
        )

        terrain = twin.radio.get_terrain(
            (source.x + target.x) / 2,
            (source.y + target.y) / 2
        )

        rssi = twin.radio.calculate_rssi(
            distance, terrain
        )

        probability = twin.radio.delivery_probability(
            rssi
        )

        received = rng.random() < probability

        acknowledged = (
            received
            and rng.random() < probability
        )

        outcomes[(a, b)] = acknowledged

    return outcomes


def test_path(path, outcomes):

    if not path:
        return 0, 0

    transmissions = 0

    for a, b in zip(path, path[1:]):

        transmissions += 1

        if not outcomes.get((a, b), False):
            return 0, transmissions

    return 1, transmissions


print("\nTREKKO PROACTIVE ROUTING EVALUATION")
print("=" * 50)

print("Initializing communication history...")

update_history(
    twin.generate_dataset(samples=10000)
)

results = []

for i in range(TOTAL_TESTS):

    if i % 10 == 0:

        update_history(
            twin.simulate_step(attempts=100)
        )

        build_network()

    nodes = list(routing.graph.nodes)

    if len(nodes) < 2:
        break

    source, destination = rng.sample(nodes, 2)

    paths = {
        "conventional": get_path(
            source, destination
        ),

        "adaptive": get_path(
            source, destination, "base_cost"
        ),

        "proactive": get_path(
            source, destination, "proactive_cost"
        )
    }

    outcomes = generate_outcomes()

    record = {
        "test_id": i + 1,
        "source": source,
        "destination": destination
    }

    for name, path in paths.items():

        success, transmissions = test_path(
            path, outcomes
        )

        record[f"{name}_success"] = success
        record[f"{name}_transmissions"] = transmissions
        record[f"{name}_route_found"] = int(bool(path))

    results.append(record)

    if (i + 1) % 50 == 0:

        print(f"Completed {i + 1}/{TOTAL_TESTS}")


df = pd.DataFrame(results)

if df.empty:
    raise RuntimeError("No evaluation records generated")

df.to_csv(
    OUTPUT / "proactive_routing_evaluation.csv",
    index=False
)

print("\nFINAL RESULTS")
print("=" * 50)

print("Total tests:", len(df))

rates = {}

for name in [
    "conventional",
    "adaptive",
    "proactive"
]:

    rate = df[f"{name}_success"].mean() * 100

    rates[name] = rate

    print(f"\n{name.upper()}")

    print("Delivery rate:", round(rate, 2), "%")

    print(
        "Average transmissions:",
        round(
            df[f"{name}_transmissions"].mean(), 2
        )
    )

    print(
        "Route availability:",
        round(
            df[f"{name}_route_found"].mean() * 100, 2
        ),
        "%"
    )


known = sum(
    edge["failure_risk"] is not None
    for _, _, edge in routing.graph.edges(data=True)
)

total_links = routing.graph.number_of_edges()

print("\nFINAL NETWORK")

print("Total links:", total_links)
print("Links with failure predictions:", known)

print(
    "Failure prediction coverage:",
    round(known / max(total_links, 1) * 100, 2),
    "%"
)


plt.figure(figsize=(9, 5))

plt.bar(
    list(rates.keys()),
    list(rates.values())
)

plt.ylabel("Confirmed delivery rate (%)")
plt.title("TREKKO Routing Strategy Comparison")
plt.ylim(0, 100)
plt.tight_layout()

plt.savefig(
    OUTPUT / "proactive_routing_comparison.png",
    dpi=200
)

plt.close()

print("\nResults saved:", OUTPUT)
