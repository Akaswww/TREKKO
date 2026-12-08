
import uuid
import httpx

from pprint import pprint


BASE_URL = "http://127.0.0.1:8000/api/v1"

SESSION_ID = "LIVE-001"


print("\nTREKKO SMART CHECK-IN API")
print("=" * 55)


with httpx.Client(timeout=30) as client:

    for answer in [
        "I_AM_OK",
        "RESTING",
        "NEED_HELP"
    ]:

        print("\nSCENARIO:", answer)

        request = {
            "session_id": SESSION_ID,
            "device_id": "TRK-005",
            "reason": (
                f"SIMULATED TEST {uuid.uuid4().hex}"
            )
        }

        response = client.post(
            f"{BASE_URL}/checkins",
            json=request
        )

        response.raise_for_status()

        result = response.json()

        assert result["status"] == "PENDING"

        checkin_id = result["checkin_id"]

        print("\nCheck-in created:")
        pprint(result)

        response = client.post(
            f"{BASE_URL}/checkins",
            json=request
        )

        response.raise_for_status()

        assert response.json()["duplicate"] is True

        print("Duplicate prevention: PASSED")

        response = client.patch(
            f"{BASE_URL}/checkins/"
            f"{SESSION_ID}/{checkin_id}/respond",
            json={
                "device_id": "TRK-002",
                "response": answer
            }
        )

        assert response.status_code == 400

        print("Device mismatch test: PASSED")

        response = client.patch(
            f"{BASE_URL}/checkins/"
            f"{SESSION_ID}/{checkin_id}/respond",
            json={
                "device_id": "TRK-005",
                "response": answer
            }
        )

        response.raise_for_status()

        result = response.json()

        assert result["status"] == "RESPONDED"

        assert result["response"] == answer

        print("\nCheck-in response:")
        pprint(result)

        print("-" * 55)

    response = client.get(
        f"{BASE_URL}/alerts/{SESSION_ID}"
    )

    response.raise_for_status()

    alerts = response.json()["alerts"]

    assert any(
        alert["alert_type"] == "HELP_REQUESTED"
        and alert["details"].get("checkin_id") == checkin_id
        for alert in alerts
        if alert.get("details")
    )

    print("\nHelp request alert: PASSED")


print("\nAll smart check-in API tests passed.")
