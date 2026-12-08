
import httpx

from pprint import pprint


BASE_URL = "http://127.0.0.1:8000/api/v1"

SESSION_ID = "LIVE-001"


print("\nTREKKO AUTOMATIC SAFETY MONITOR")
print("=" * 55)


with httpx.Client(timeout=60) as client:

    response = client.get(
        f"{BASE_URL}/alerts/{SESSION_ID}"
    )

    response.raise_for_status()

    result = response.json()

    print(
        "Total alerts:",
        result["total_alerts"]
    )

    for alert in result["alerts"]:

        print("\nAlert:")

        pprint({
            "alert_id": alert["alert_id"],
            "device_id": alert["device_id"],
            "alert_type": alert["alert_type"],
            "priority": alert["priority"],
            "status": alert["status"],
            "created_at": alert["created_at"]
        })

        print("-" * 55)


print("\nSafety alert retrieval completed.")
