
import sys
import math
import random
from pathlib import Path

import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.simulation.digital_twin import TrekkoDigitalTwin
from app.ml.network.adaptive_routing import AdaptiveRouting


# Independent simulation session, not used for training.
twin = TrekkoDigitalTwin(
    num_nodes=50,
    seed=100
)

routing = AdaptiveRouting()

rng = random.Random(200)

MAX_DISTANCE = 2000
MIN_BATTERY = 5
TOTAL_TESTS = 200

OUTPUT = ROOT / "experiments/network"
OUTPUT.mkdir(parents=True, exist_ok=True)


def build_network():

    routing.graph.clear()

    nodes = twin.mobility.nodes

    for node in nodes:

        if node.battery >= MIN_BATTERY:

            routing.add_node(node.node_id)

    candidates = []
    features_list = []

    for source in nodes:

        for target in nodes:

            if source.node_id == target.node_id:
                continue

            if min(source.battery, target.battery) < MIN_BATTERY:
                continue

            distance = twin.mobility.distance(
                source, target
            )

            if distance > MAX_DISTANCE:
                continue

            terrain = twin.radio.get_terrain(
                (source.x + target.x) / 2,
                (source.y + target.y) / 2
            )

            history = twin.telemetry.get_features(
                source.node_id,
                target.node_id
            )

            features = {
                "distance_m": distance,
                "terrain": terrain,
                "relative_speed_mps": abs(
                    source.speed - target.speed
                ),
                "battery_percent": source.battery,
                **history
            }

            candidates.append(
                (source.node_id, target.node_id)
            )

            features_list.append(features)

    if not features_list:
        return

    # Batch prediction is faster than predicting
    # each connection separately.
    probabilities = (
        routing.predictor.model.predict_proba(
            pd.DataFrame(features_list)
        )[:, 1]
    )

    for (source, target), probability in zip(
        candidates, probabilities
    ):

        probability = max(
            0.000001,
            min(1.0, float(probability))
        )

        routing.graph.add_edge(
            source,
            target,
            probability=probability,
            weight=-math.log(probability)
        )


def simulate_route(path, link_outcomes):

    if not path:
        return 0, 0

    transmissions = 0

    for source, target in zip(path, path[1:]):

        transmissions += 1

        if not link_outcomes[(source, target)]:
            return 0, transmissions

    return 1, transmissions


def generate_link_outcomes():

    nodes = {
        node.node_id: node
        for node in twin.mobility.nodes
    }

    outcomes = {}

    for source, target in routing.graph.edges:

        a = nodes[source]
        b = nodes[target]

        distance = twin.mobility.distance(a, b)

        terrain = twin.radio.get_terrain(
            (a.x + b.x) / 2,
            (a.y + b.y) / 2
        )

        rssi = twin.radio.calculate_rssi(
            distance, terrain
        )

        probability = twin.radio.delivery_probability(
            rssi
        )

        # Simulate packet reception and ACK separately.
        received = rng.random() < probability

        acknowledged = (
            received
            and rng.random() < probability
        )

        outcomes[(source, target)] = acknowledged

    return outcomes


print("\nTREKKO AUTOMATIC MESH EVALUATION")
print("=" * 50)

# Generate historical link observations.
print("Initializing communication history...")

twin.generate_dataset(samples=5000)

records = []

for i in range(TOTAL_TESTS):

    # Refresh network after every 10 evaluations.
    if i % 10 == 0:

        twin.simulate_step(attempts=100)

        build_network()

    available_nodes = list(routing.graph.nodes)

    if len(available_nodes) < 2:
        break

    source, destination = rng.sample(
        available_nodes, 2
    )

    normal = routing.get_route(
        source, destination, use_ai=False
    )

    ai = routing.get_route(
        source, destination, use_ai=True
    )

    # Both algorithms face the same sampled link
    # outcomes for a fair paired comparison.
    outcomes = generate_link_outcomes()

    normal_success, normal_tx = simulate_route(
        normal["path"], outcomes
    )

    ai_success, ai_tx = simulate_route(
        ai["path"], outcomes
    )

    records.append({
        "test_id": i + 1,
        "source": source,
        "destination": destination,
        "normal_route_found": int(bool(normal["path"])),
        "ai_route_found": int(bool(ai["path"])),
        "normal_hops": normal["hops"],
        "ai_hops": ai["hops"],
        "normal_success": normal_success,
        "ai_success": ai_success,
        "normal_transmissions": normal_tx,
        "ai_transmissions": ai_tx
    })

    if (i + 1) % 20 == 0:

        print(
            f"Completed {i + 1}/{TOTAL_TESTS} tests"
        )


df = pd.DataFrame(records)

if df.empty:
    raise RuntimeError("No routing tests completed.")

df.to_csv(
    OUTPUT / "routing_evaluation.csv",
    index=False
)

normal_rate = df["normal_success"].mean() * 100
ai_rate = df["ai_success"].mean() * 100

print("\nFINAL ROUTING RESULTS")
print("=" * 50)

print("Total tests:", len(df))

print(
    "Network nodes:",
    routing.graph.number_of_nodes()
)

print(
    "Network links:",
    routing.graph.number_of_edges()
)

print(
    "Conventional confirmed delivery rate:",
    round(normal_rate, 2), "%"
)

print(
    "AI confirmed delivery rate:",
    round(ai_rate, 2), "%"
)

print(
    "Improvement:",
    round(ai_rate - normal_rate, 2),
    "percentage points"
)

print(
    "Conventional average transmissions:",
    round(df["normal_transmissions"].mean(), 2)
)

print(
    "AI average transmissions:",
    round(df["ai_transmissions"].mean(), 2)
)

print(
    "Conventional route availability:",
    round(df["normal_route_found"].mean() * 100, 2),
    "%"
)

print(
    "AI route availability:",
    round(df["ai_route_found"].mean() * 100, 2),
    "%"
)


# Performance comparison chart.
plt.figure(figsize=(8, 5))

plt.bar(
    ["Shortest Hop", "AI Routing"],
    [normal_rate, ai_rate]
)

plt.ylabel("Confirmed delivery rate (%)")
plt.title("TREKKO Routing Performance - Simulation")
plt.ylim(0, 100)
plt.tight_layout()

plt.savefig(
    OUTPUT / "routing_comparison.png",
    dpi=200
)

plt.close()


# Visualize the final network.
positions = {
    node.node_id: (node.x, node.y)
    for node in twin.mobility.nodes
    if node.node_id in routing.graph
}

plt.figure(figsize=(12, 9))

nx.draw_networkx(
    routing.graph,
    pos=positions,
    node_size=250,
    font_size=6,
    edge_color="gray",
    alpha=0.6,
    arrows=False
)

plt.title("TREKKO - 50 Node Mesh Network")
plt.tight_layout()

plt.savefig(
    OUTPUT / "mesh_network.png",
    dpi=200
)

plt.close()

print("\nResults saved in:", OUTPUT)
