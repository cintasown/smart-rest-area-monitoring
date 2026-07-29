"""
EventRepository (Repository Pattern).

Fase 1 memakai sqlite3 stdlib langsung (tanpa SQLAlchemy) supaya tidak
menambah dependency. Semua kode lain (EventBus subscriber, dashboard)
hanya bicara lewat method save_event()/query_recent() di kelas ini -
kalau nanti pindah ke Postgres/TimescaleDB, cukup ganti isi file ini.
"""
import json
import os
import sqlite3
import threading
from datetime import datetime


SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp REAL NOT NULL,
    camera_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    risk_score REAL,
    risk_level TEXT,
    metadata TEXT
);
"""


class EventRepository:
    def __init__(self, db_path: str = "data/events.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def _init_db(self):
        with self._lock, self._connect() as conn:
            conn.execute(SCHEMA)
            conn.commit()

    def save_event(self, event_type: str, payload: dict):
        with self._lock, self._connect() as conn:
            conn.execute(
                "INSERT INTO events (timestamp, camera_id, event_type, risk_score, risk_level, metadata) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    payload.get("timestamp", datetime.now().timestamp()),
                    payload.get("camera_id"),
                    event_type,
                    payload.get("risk_score"),
                    payload.get("risk_level"),
                    json.dumps(payload, default=str),
                ),
            )
            conn.commit()

    def query_recent(self, camera_id: str | None = None, limit: int = 100):
        with self._lock, self._connect() as conn:
            conn.row_factory = sqlite3.Row
            if camera_id:
                cur = conn.execute(
                    "SELECT * FROM events WHERE camera_id = ? ORDER BY timestamp DESC LIMIT ?",
                    (camera_id, limit),
                )
            else:
                cur = conn.execute(
                    "SELECT * FROM events ORDER BY timestamp DESC LIMIT ?", (limit,)
                )
            return [dict(row) for row in cur.fetchall()]
