
from sqlalchemy import select

from app.communication.packet import MessagePacket

from app.communication.message_store import MessageStore

from app.database.models import (
    SessionMember,
    TrekSession
)


class MessagingService:

    def __init__(self):

        self.store = MessageStore()

    def validate_member(
        self,
        db,
        session_id,
        device_id
    ):

        member = db.scalar(
            select(SessionMember).where(
                SessionMember.session_id == session_id,
                SessionMember.device_id == device_id
            )
        )

        if member is None:

            raise ValueError(
                f"{device_id} is not a session member"
            )

    def send_message(self, db, request):

        session = db.get(
            TrekSession,
            request.session_id
        )

        if session is None or session.status != "ACTIVE":
            raise ValueError("Active session not found")

        self.validate_member(
            db,
            request.session_id,
            request.source_node
        )

        self.validate_member(
            db,
            request.session_id,
            request.destination_node
        )

        text = request.text.strip()

        if not text:
            raise ValueError("Message cannot be empty")

        if len(text.encode("utf-8")) > 160:
            raise ValueError("Message exceeds 160 bytes")

        packet = MessagePacket.create(
            source_node=request.source_node,
            destination_node=request.destination_node,
            message_type="TEXT",
            payload={
                "session_id": request.session_id,
                "text": text
            }
        )

        if not self.store.enqueue(packet):
            raise RuntimeError("Message could not be queued")

        return {
            "message_id": packet.message_id,
            "session_id": request.session_id,
            "source_node": packet.source_node,
            "destination_node": packet.destination_node,
            "text": text,
            "status": "PENDING",
            "priority": packet.priority,
            "timestamp": packet.timestamp
        }

    def get_messages(self, session_id, device_id):

        import json

        results = []

        for row in self.store.get_messages():

            packet = json.loads(
                row["packet_json"]
            )

            payload = packet["payload"]

            if payload.get("session_id") != session_id:
                continue

            if device_id not in {
                packet["source_node"],
                packet["destination_node"]
            }:
                continue

            if packet["message_type"] != "TEXT":
                continue

            results.append({
                **packet,
                "status": row["status"],
                "attempts": row["attempts"]
            })

        return results
