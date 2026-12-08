
import sys
from pathlib import Path
from pprint import pprint

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.simulation.mobility import MobilitySimulator
from app.simulation.radio_model import RadioModel
from app.simulation.packet_simulator import PacketSimulator


mobility = MobilitySimulator(num_nodes=50)
radio = RadioModel()
packets = PacketSimulator()

mobility.move(seconds=10)

a = mobility.nodes[0]
b = mobility.nodes[1]

distance = mobility.distance(a, b)

terrain = radio.get_terrain(
    (a.x + b.x) / 2,
    (a.y + b.y) / 2
)

rssi = radio.calculate_rssi(distance, terrain)
snr = radio.calculate_snr(rssi)

probability = radio.delivery_probability(rssi)

result = packets.transmit(
    a.node_id,
    b.node_id,
    probability
)

print("\nTREKKO SIMULATION TEST")
print("=" * 40)

pprint({
    "distance_m": round(distance, 2),
    "terrain": terrain,
    "rssi_dbm": rssi,
    "snr_db": snr,
    "estimated_reception_probability": round(probability, 4),
    **result
}, sort_dicts=False)
