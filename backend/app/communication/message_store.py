
import sqlite3
import time

from pathlib import Path

from .packet import MessagePacket


ROOT = Path(__file__).resolve().parents[3]


class MessageStore:

    def __init__(self, db_path=None):

        self.db_path = Path(
            db_path or ROOT / "datasets/local/messages.db"
        )

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

    def connect(self):

        connection = sqlite3.connect(
            self.db_path,
            timeout=10
        )

        connection.row_factory = sqlite3.Row

        return connection

    def initialize(self):

        with self.connect() as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    message_id TEXT PRIMARY KEY,
                    packet_json TEXT NOT NULL,
                    source_node TEXT NOT NULL,
                    destination_node TEXT NOT NULL,
                    message_type TEXT NOT NULL,
                    priority INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    attempts INTEGER DEFAULT 0,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL
                )
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_message_queue
                ON messages(status, priority, created_at)
            """)

    def enqueue(self, packet):

        with self.connect() as conn:

            cursor = conn.execute("""
                INSERT OR IGNORE INTO messages (
                    message_id,
                    packet_json,
                    source_node,
                    destination_node,
                    message_type,
                    priority,
                    status,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                packet.message_id,
                packet.to_json(),
                packet.source_node,
                packet.destination_node,
                packet.message_type,
                packet.priority,
                "PENDING",
                packet.timestamp,
                time.time()
            ))

            return cursor.rowcount == 1

    def pending_messages(self, limit=100):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT packet_json
                FROM messages
                WHERE status = 'PENDING'
                ORDER BY priority DESC, created_at ASC
                LIMIT ?
            """, (limit,)).fetchall()

        return [
            MessagePacket.from_json(
                row["packet_json"]
            )
            for row in rows
        ]

    def mark_sent(self, message_id):

        with self.connect() as conn:

            conn.execute("""
                UPDATE messages
                SET status = 'SENT',
                    attempts = attempts + 1,
                    updated_at = ?
                WHERE message_id = ?
                AND status = 'PENDING'
            """, (
                time.time(),
                message_id
            ))

    def mark_delivered(self, message_id):

        with self.connect() as conn:

            conn.execute("""
                UPDATE messages
                SET status = 'DELIVERED',
                    updated_at = ?
                WHERE message_id = ?
                AND status IN ('PENDING', 'SENT')
            """, (
                time.time(),
                message_id
            ))

    def retry_unconfirmed(
        self,
        timeout_s=60,
        max_attempts=3
    ):

        cutoff = time.time() - timeout_s

        with self.connect() as conn:

            conn.execute("""
                UPDATE messages
                SET status = 'PENDING',
                    updated_at = ?
                WHERE status = 'SENT'
                AND updated_at <= ?
                AND attempts < ?
            """, (
                time.time(),
                cutoff,
                max_attempts
            ))

            conn.execute("""
                UPDATE messages
                SET status = 'UNCONFIRMED',
                    updated_at = ?
                WHERE status = 'SENT'
                AND updated_at <= ?
                AND attempts >= ?
            """, (
                time.time(),
                cutoff,
                max_attempts
            ))

    def get_messages(self):

        with self.connect() as conn:

            rows = conn.execute("""
                SELECT *
                FROM messages
                ORDER BY created_at ASC
            """).fetchall()

        return [dict(row) for row in rows]
