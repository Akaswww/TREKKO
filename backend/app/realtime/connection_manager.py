
import asyncio
import logging

from collections import defaultdict

from fastapi import WebSocket


logger = logging.getLogger(__name__)


class ConnectionManager:

    def __init__(self):

        self.connections = defaultdict(set)

    async def connect(
        self,
        websocket: WebSocket,
        session_id: str
    ):

        await websocket.accept()

        self.connections[session_id].add(
            websocket
        )

        logger.info(
            "WebSocket connected: %s",
            session_id
        )

    def disconnect(
        self,
        websocket: WebSocket,
        session_id: str
    ):

        clients = self.connections.get(
            session_id
        )

        if clients is not None:

            clients.discard(websocket)

            if not clients:
                self.connections.pop(
                    session_id, None
                )

    async def send_event(
        self,
        websocket,
        event
    ):

        await asyncio.wait_for(
            websocket.send_json(event),
            timeout=5
        )

    async def broadcast(
        self,
        session_id,
        event
    ):

        clients = list(
            self.connections.get(
                session_id, set()
            )
        )

        if not clients:
            return

        results = await asyncio.gather(
            *[
                self.send_event(client, event)
                for client in clients
            ],
            return_exceptions=True
        )

        for client, result in zip(
            clients, results
        ):

            if isinstance(result, Exception):

                self.disconnect(
                    client,
                    session_id
                )

    def connection_count(self, session_id):

        return len(
            self.connections.get(
                session_id, set()
            )
        )


manager = ConnectionManager()
