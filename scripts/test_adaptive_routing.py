
import sys
from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.ml.network.adaptive_routing import AdaptiveRouting


routing = AdaptiveRouting()


def make_features(
    distance,
    terrain,
    rssi,
    delivery_ratio
):

    return {
        "distance_m": distance,
        "terrain": terrain,
        "relative_speed_mps": 0.2,
        "battery_percent": 95,
        "previous_rssi_dbm": rssi,
        "previous_snr_db": rssi + 120,
        "recent_delivery_ratio": delivery_ratio,
        "history_count": 15
    }


links = [

    (
        "A", "B",
        make_features(200, "open", -85, 0.95)
    ),

    (
        "B", "C",
        make_features(250, "open", -88, 0.90)
    ),

    (
        "C", "E",
        make_features(300, "open", -90, 0.85)
    ),

    (
        "A", "D",
        make_features(1000, "forest", -110, 0.30)
    ),

    (
        "D", "E",
        make_features(1200, "ridge", -118, 0.20)
    ),

    (
        "B", "D",
        make_features(600, "forest", -100, 0.60)
    )
]


print("\nTREKKO NETWORK LINKS")
print("=" * 45)

for source, target, features in links:

    prediction = routing.add_link(
        source,
        target,
        features
    )

    print(
        f"{source} -> {target}: "
        f"{prediction['delivery_percentage']}%"
    )


print("\nCONVENTIONAL ROUTING")
print("=" * 45)

pprint(
    routing.get_route("A", "E", use_ai=False),
    sort_dicts=False
)


print("\nAI ADAPTIVE ROUTING")
print("=" * 45)

pprint(
    routing.get_route("A", "E", use_ai=True),
    sort_dicts=False
)


print("\nSIMULATING NODE C FAILURE")
print("=" * 45)

routing.remove_node("C")


print("\nAI NETWORK RECOVERY")
print("=" * 45)

pprint(
    routing.get_route("A", "E", use_ai=True),
    sort_dicts=False
)
