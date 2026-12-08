
import httpx
from pprint import pprint


BASE_URL = "http://127.0.0.1:8000/api/v1"


print("\nTREKKO OFFLINE MESSAGING API")
print("=" * 55)


with httpx.Client(timeout=30) as client:

    response = client.post(
        f"{BASE_URL}/messages",
        json={
            "session_id": "LIVE-001",
            "source_node": "TRK-001",
            "destination_node": "TRK-002",
            "text": "Reached the first rest point."
        }
    )

    response.raise_for_status()

    result = response.json()

    print("\nMESSAGE QUEUED")
    pprint(result)

    assert result["status"] == "PENDING"

    response = client.get(
        f"{BASE_URL}/messages/LIVE-001/TRK-001"
    )

    response.raise_for_status()

    messages = response.json()

    print("\nSENDER MESSAGE HISTORY")
    pprint(messages)

    assert any(
        message["message_id"] == result["message_id"]
        for message in messages["messages"]
    )

    print("\nAll messaging API tests passed.")
