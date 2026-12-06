"""Small SQLite store for chat requests and their latest progress state."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from app.models import ChatResponse, Progress


class ProgressStore:
    def __init__(self, database_path: str | Path = "data/progress.sqlite3") -> None:
        self.database_path = Path(database_path)
        if str(self.database_path) != ":memory:":
            self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(str(self.database_path), timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS progress (
                    request_id TEXT PRIMARY KEY,
                    agent TEXT NOT NULL,
                    status TEXT NOT NULL,
                    message TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    response_json TEXT
                )"""
            )

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    def update(self, request_id: str, agent: str, status: str, message: str, response: ChatResponse | None = None) -> Progress:
        timestamp = self._timestamp()
        with self._connect() as connection:
            connection.execute(
                """INSERT INTO progress(request_id, agent, status, message, updated_at, response_json)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(request_id) DO UPDATE SET
                     agent=excluded.agent, status=excluded.status, message=excluded.message,
                     updated_at=excluded.updated_at, response_json=excluded.response_json""",
                (request_id, agent, status, message, timestamp, response.model_dump_json() if response else None),
            )
        return Progress(request_id=request_id, agent=agent, status=status, message=message, updated_at=timestamp)

    def get(self, request_id: str) -> Progress | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT request_id, agent, status, message, updated_at FROM progress WHERE request_id = ?",
                (request_id,),
            ).fetchone()
        if row is None:
            return None
        return Progress(**dict(row))

    def get_response(self, request_id: str) -> ChatResponse | None:
        with self._connect() as connection:
            row = connection.execute("SELECT response_json FROM progress WHERE request_id = ?", (request_id,)).fetchone()
        if row is None or row["response_json"] is None:
            return None
        return ChatResponse.model_validate(json.loads(row["response_json"]))
