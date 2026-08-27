import hashlib
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path


class DeviceRepository:
    def __init__(self, database_url: str):
        prefix = "sqlite:///"
        if not database_url.startswith(prefix):
            raise ValueError("MVP currently supports sqlite database URLs only")
        self.path = Path(database_url.removeprefix(prefix))
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def initialize(self) -> None:
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS devices (
                    device_id TEXT PRIMARY KEY,
                    device_name TEXT NOT NULL,
                    room_id TEXT NOT NULL,
                    token_hash TEXT NOT NULL,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def enroll(self, device_id: str, device_name: str, room_id: str) -> str:
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute(
                """
                INSERT INTO devices(device_id, device_name, room_id, token_hash)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(device_id) DO UPDATE SET
                    device_name=excluded.device_name,
                    room_id=excluded.room_id,
                    token_hash=excluded.token_hash,
                    updated_at=CURRENT_TIMESTAMP
                """,
                (device_id, device_name, room_id, token_hash),
            )
        return token

    def verify(self, room_id: str, token: str) -> bool:
        if not token:
            return False
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        with closing(sqlite3.connect(self.path)) as connection, connection:
            row = connection.execute(
                "SELECT 1 FROM devices WHERE room_id = ? AND token_hash = ?",
                (room_id, token_hash),
            ).fetchone()
        return row is not None
