import json
import sqlite3
import uuid
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from .models import DisplayConfig


GLOBAL_SCOPE = "global"


class DisplayConfigRepository:
    def __init__(self, database_url: str):
        prefix = "sqlite:///"
        if not database_url.startswith(prefix):
            raise ValueError("Only sqlite database URLs are supported")
        self.path = Path(database_url.removeprefix(prefix))
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def initialize(self) -> None:
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS display_configs (
                    scope TEXT PRIMARY KEY,
                    config_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            if self._read(connection, GLOBAL_SCOPE) is None:
                self._write(connection, GLOBAL_SCOPE, DisplayConfig())

    def get(self, scope: str) -> DisplayConfig:
        with closing(sqlite3.connect(self.path)) as connection:
            selected = self._read(connection, scope)
            if selected is not None:
                return selected
            global_config = self._read(connection, GLOBAL_SCOPE)
        return global_config or DisplayConfig()

    def has_override(self, scope: str) -> bool:
        if scope == GLOBAL_SCOPE:
            return True
        with closing(sqlite3.connect(self.path)) as connection:
            return self._read(connection, scope) is not None

    def save(self, scope: str, config: DisplayConfig) -> DisplayConfig:
        config = config.model_copy(update={"version": uuid.uuid4().hex})
        with closing(sqlite3.connect(self.path)) as connection, connection:
            self._write(connection, scope, config)
        return config

    def remove_override(self, scope: str) -> None:
        if scope == GLOBAL_SCOPE:
            raise ValueError("Global config cannot be removed")
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("DELETE FROM display_configs WHERE scope = ?", (scope,))

    @staticmethod
    def _read(connection: sqlite3.Connection, scope: str) -> DisplayConfig | None:
        row = connection.execute("SELECT config_json FROM display_configs WHERE scope = ?", (scope,)).fetchone()
        return DisplayConfig.model_validate_json(row[0]) if row else None

    @staticmethod
    def _write(connection: sqlite3.Connection, scope: str, config: DisplayConfig) -> None:
        connection.execute(
            """
            INSERT INTO display_configs(scope, config_json, updated_at) VALUES (?, ?, ?)
            ON CONFLICT(scope) DO UPDATE SET config_json=excluded.config_json, updated_at=excluded.updated_at
            """,
            (scope, json.dumps(config.model_dump(), ensure_ascii=False), datetime.now(timezone.utc).isoformat()),
        )
