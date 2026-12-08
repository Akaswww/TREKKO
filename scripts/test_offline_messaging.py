
import sys

from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.communication.packet import MessagePacket
from app.communication.message_store import MessageStore


print("\nTREKKO OFFLINE MESSAGING")
print("=" * 55)

with TemporaryDirectory() as directory:

    db_path = Path(directory) / "test_messages.db"

    store = MessageStore(db_path)

    packets = [

        MessagePacket.create(
            "TRK-001",
            "TRK-002",
            "TEXT",
            {"text": "Reached the rest point"}
        ),

        MessagePacket.create(
            "TRK-003",
            "TRK-001",
            "GPS",
            {
                "latitude": 30.45,
                "longitude": 78.10,
                "altitude_m": 2500
            }
        ),

        MessagePacket.create(
            "TRK-004",
            "TRK-001",
            "SOS",
            {"text": "Test emergency request"}
        ),

        MessagePacket.create(
            "TRK-001",
            "TRK-005",
            "CHECKIN",
            {"text": "Confirm your status"}
        )
    ]

    for packet in packets:

        store.enqueue(packet)

    print("\nPRIORITY QUEUE")

    pending = store.pending_messages()

    for packet in pending:

        print(
            packet.message_type,
            "| Priority:", packet.priority,
            "| From:", packet.source_node,
            "| To:", packet.destination_node
        )

    assert pending[0].message_type == "SOS"

    print("\nDUPLICATE DETECTION")

    duplicate = store.enqueue(packets[0])

    assert duplicate is False

    print("Duplicate accepted:", duplicate)

    print("\nRELAY TEST")

    relayed = packets[0].relay()

    assert relayed.ttl == packets[0].ttl - 1
    assert relayed.message_id == packets[0].message_id

    print("Original TTL:", packets[0].ttl)
    print("Relayed TTL:", relayed.ttl)

    print("\nSIMULATED TRANSMISSION")

    for packet in pending:

        store.mark_sent(packet.message_id)

        # Simulated acknowledgement.
        if packet.message_type == "TEXT":

            store.mark_delivered(
                packet.message_id
            )

    print("\nRESTARTING MESSAGE STORE")

    store = MessageStore(db_path)

    assert len(store.get_messages()) == 4

    print("Stored messages recovered:", 4)

    print("\nRETRY TEST")

    store.retry_unconfirmed(
        timeout_s=0,
        max_attempts=3
    )

    print("\nFINAL MESSAGE STATUS")

    for message in store.get_messages():

        print(
            message["message_type"],
            "| Status:", message["status"],
            "| Attempts:", message["attempts"]
        )

    assert len(store.pending_messages()) == 3

    print("\nAll offline messaging tests passed.")
