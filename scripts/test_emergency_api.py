
import uuid
import httpx

from pprint import pprint


BASE_URL = "http://127.0.0.1:8000/api/v1"

SESSION_ID = "LIVE-001"


print("\nTREKKO EMERGENCY SOS TEST")
print("=" * 55)


with httpx.Client(timeout=30) as client:

    packet = {
        "session_id": SESSION_ID,
        "device_id": "TRK-005",
        "packet_id": uuid.uuid4().hex,
        "message": "SIMULATED SOS - Prototype test"
    }

    print("\n1. ACTIVATING SOS")

    response = client.post(
        f"{BASE_URL}/emergency/sos",
        json=packet
    )

    response.raise_for_status()

    result = response.json()

    pprint(result)

    assert result["status"] == "ACTIVE"
    assert result["delivery_status"] == "PENDING"

    sos_id = result["sos_id"]

    print("\n2. DUPLICATE SOS TEST")

    response = client.post(
        f"{BASE_URL}/emergency/sos",
        json=packet
    )

    response.raise_for_status()

    assert response.json()["duplicate"] is True

    pprint(response.json())

    print("\n3. UNAUTHORIZED ACKNOWLEDGEMENT TEST")

    response = client.patch(
        f"{BASE_URL}/emergency/sos/"
        f"{SESSION_ID}/{sos_id}/acknowledge",
        json={
            "device_id": "TRK-002"
        }
    )

    assert response.status_code == 400

    print("Non-leader acknowledgement rejected.")

    print("\n4. LEADER ACKNOWLEDGEMENT")

    response = client.patch(
        f"{BASE_URL}/emergency/sos/"
        f"{SESSION_ID}/{sos_id}/acknowledge",
        json={
            "device_id": "TRK-001"
        }
    )

    response.raise_for_status()

    result = response.json()

    pprint(result)

    assert result["status"] == "ACKNOWLEDGED"

    print("\n5. RETRIEVING SOS HISTORY")

    response = client.get(
        f"{BASE_URL}/emergency/sos/{SESSION_ID}"
    )

    response.raise_for_status()

    pprint(response.json())

    print("\nAll emergency API tests passed.")
