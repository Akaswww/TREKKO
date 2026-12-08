
import uuid
from datetime import datetime, timezone

import httpx


BASE_URL = "http://127.0.0.1:8000/api/v1"

packet = {
    "packet_id": uuid.uuid4().hex,
    "session_id": "LIVE-001",
    "device_id": "TRK-001",
    "latitude": 30.448684,
    "longitude": 78.156799,
    "altitude_m": 2894.19,
    "speed_mps": 0.791,
    "heading_deg": 90,
    "battery_percent": 95,
    "gps_accuracy_m": 5,
    "timestamp": datetime.now(
        timezone.utc
    ).isoformat(),
    "data_source": "synthetic"
}


print("\nTREKKO TELEMETRY API TEST")
print("=" * 55)


with httpx.Client(timeout=30) as client:

    print("\n1. Sending GPS packet")

    response = client.post(
        f"{BASE_URL}/telemetry",
        json=packet
    )

    response.raise_for_status()

    print(response.json())

    assert response.json()["stored"] is True

    print("\n2. Testing duplicate detection")

    response = client.post(
        f"{BASE_URL}/telemetry",
        json=packet
    )

    response.raise_for_status()

    print(response.json())

    assert response.json()["status"] == "DUPLICATE"

    print("\n3. Retrieving latest GPS observation")

    response = client.get(
        f"{BASE_URL}/telemetry/"
        "DEMO-001/TRK-001/latest"
    )

    response.raise_for_status()

    print(response.json())

    print("\n4. Testing invalid coordinates")

    invalid = {
        **packet,
        "packet_id": uuid.uuid4().hex,
        "latitude": 200
    }

    response = client.post(
        f"{BASE_URL}/telemetry",
        json=invalid
    )

    print("HTTP status:", response.status_code)

    assert response.status_code == 422

    print("\n5. Testing unregistered device")

    invalid = {
        **packet,
        "packet_id": uuid.uuid4().hex,
        "device_id": "TRK-999"
    }

    response = client.post(
        f"{BASE_URL}/telemetry",
        json=invalid
    )

    print("HTTP status:", response.status_code)

    assert response.status_code == 400


print("\nAll telemetry API tests passed.")
