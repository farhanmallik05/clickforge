"""SQLite run ledger for tracking task generation, repair attempts, and rewards."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class TaskRunRecord:
    """Single task attempt recorded in the ClickForge ledger."""

    task_id: str
    attempt: int
    gate: str
    reward: float | None
    status: str
    stderr_excerpt: str = ""


class RunLedger:
    """Lightweight SQLite persistence for task generation and Harbor gate results."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS task_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    attempt INTEGER NOT NULL,
                    gate TEXT NOT NULL,
                    reward REAL,
                    status TEXT NOT NULL,
                    stderr_excerpt TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                )
                """
            )

    def record(self, entry: TaskRunRecord) -> None:
        """Insert a task run entry into the ledger."""
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO task_runs (task_id, attempt, gate, reward, status, stderr_excerpt, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entry.task_id,
                    entry.attempt,
                    entry.gate,
                    entry.reward,
                    entry.status,
                    entry.stderr_excerpt,
                    now,
                ),
            )

    def list_runs(self, task_id: str | None = None) -> list[TaskRunRecord]:
        """Retrieve recorded runs, optionally filtered by task_id."""
        query = "SELECT task_id, attempt, gate, reward, status, stderr_excerpt FROM task_runs"
        params: tuple[str, ...] = ()
        if task_id is not None:
            query += " WHERE task_id = ?"
            params = (task_id,)
        query += " ORDER BY id ASC"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

        return [
            TaskRunRecord(
                task_id=row[0],
                attempt=row[1],
                gate=row[2],
                reward=row[3],
                status=row[4],
                stderr_excerpt=row[5],
            )
            for row in rows
        ]
