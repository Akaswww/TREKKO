
import asyncio
import json

import websockets


URL = "ws://127.0.0.1:8000/ws/LIVE-001"


async def listen():

    print("\nTREKKO REAL-TIME MONITOR")
    print("=" * 55)

    async with websockets.connect(URL) as ws:

        print("WebSocket connection established.")

        await ws.send("ping")

        while True:

            message = await ws.recv()

            event = json.loads(message)

            event_type = event.get("event")

            if event_type == "GPS_UPDATE":

                data = event["data"]

                print(
                    f"\nDevice: {data['device_id']}"
                    f"\nLatitude: {data['latitude']:.6f}"
                    f"\nLongitude: {data['longitude']:.6f}"
                    f"\nAltitude: {data['altitude_m']} m"
                    f"\nSpeed: {data['speed_mps']} m/s"
                    f"\nTimestamp: {data['timestamp']}"
                )

                print("-" * 55)

            else:

                print(event)


try:

    asyncio.run(listen())

except KeyboardInterrupt:

    print("\nReal-time monitor closed.")
