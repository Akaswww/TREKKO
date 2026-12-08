
import json
import time
import uuid

from dataclasses import dataclass, asdict, replace


PRIORITIES = {
    "SOS": 100,
    "ACK": 90,
    "CHECKIN": 80,
    "TEXT": 50,
    "GPS": 20
}


@dataclass(frozen=True)
class MessagePacket:

    message_id: str
    source_node: str
    destination_node: str
    message_type: str
    payload: dict
    timestamp: float
    ttl: int
    priority: int

    @classmethod
    def create(
        cls,
        source_node,
        destination_node,
        message_type,
        payload,
        ttl=10
    ):

        if message_type not in PRIORITIES:
            raise ValueError("Invalid message type")

        if not 1 <= ttl <= 20:
            raise ValueError("Invalid TTL")

        if not source_node or not destination_node:
            raise ValueError("Missing node identifier")

        if not isinstance(payload, dict):
            raise ValueError("Payload must be a dictionary")

        return cls(
            message_id=uuid.uuid4().hex,
            source_node=source_node,
            destination_node=destination_node,
            message_type=message_type,
            payload=payload,
            timestamp=time.time(),
            ttl=ttl,
            priority=PRIORITIES[message_type]
        )

    def relay(self):

        if self.ttl <= 0:
            raise ValueError("Hop limit reached")

        return replace(
            self,
            ttl=self.ttl - 1
        )

    def to_json(self):

        return json.dumps(
            asdict(self),
            separators=(",", ":"),
            allow_nan=False
        )

    @classmethod
    def from_json(cls, data):

        return cls(**json.loads(data))
