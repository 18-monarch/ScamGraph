"""SQLite persistence and schema management."""
from __future__ import annotations
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('reporter','analyst','admin')), created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, csrf_hash TEXT NOT NULL, expires_at TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS incidents (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT NOT NULL, category TEXT NOT NULL, source_channel TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'submitted' CHECK(status IN ('submitted','reviewed','rejected')), reporter_id INTEGER NOT NULL REFERENCES users(id), analyst_id INTEGER REFERENCES users(id), review_note TEXT, created_at TEXT NOT NULL, reviewed_at TEXT);
CREATE TABLE IF NOT EXISTS indicators (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, normalized_value TEXT NOT NULL, display_value TEXT NOT NULL, first_seen_at TEXT NOT NULL, UNIQUE(kind, normalized_value));
CREATE TABLE IF NOT EXISTS incident_indicators (incident_id INTEGER NOT NULL REFERENCES incidents(id) ON DELETE CASCADE, indicator_id INTEGER NOT NULL REFERENCES indicators(id) ON DELETE CASCADE, source TEXT NOT NULL DEFAULT 'extracted', PRIMARY KEY(incident_id, indicator_id));
CREATE TABLE IF NOT EXISTS audit_events (id INTEGER PRIMARY KEY AUTOINCREMENT, actor_id INTEGER REFERENCES users(id), incident_id INTEGER REFERENCES incidents(id), action TEXT NOT NULL, details_json TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_incidents_created ON incidents(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_indicator_lookup ON indicators(kind, normalized_value);
CREATE INDEX IF NOT EXISTS idx_incident_indicator_indicator ON incident_indicators(indicator_id);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_events(created_at DESC);
"""

class Database:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        if str(self.path) != ":memory:": self.path.parent.mkdir(parents=True, exist_ok=True)
        self._uri = str(self.path) == ":memory:"
        self._shared_uri = f"file:scamgraph_{id(self)}?mode=memory&cache=shared" if self._uri else str(self.path)
        self._keeper = self.connect() if self._uri else None
        with self.connection() as conn: conn.executescript(SCHEMA)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._shared_uri, uri=self._uri, timeout=10, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA busy_timeout = 10000")
        if not self._uri: conn.execute("PRAGMA journal_mode = WAL")
        return conn

    @contextmanager
    def connection(self):
        conn = self.connect()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def one(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        with self.connection() as conn: return conn.execute(sql, params).fetchone()

    def all(self, sql: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        with self.connection() as conn: return conn.execute(sql, params).fetchall()

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        with self.connection() as conn:
            cur = conn.execute(sql, params)
            return int(cur.lastrowid or 0)

    def audit(self, actor_id: int | None, incident_id: int | None, action: str, details: dict[str, Any], created_at: str) -> None:
        self.execute("INSERT INTO audit_events(actor_id,incident_id,action,details_json,created_at) VALUES(?,?,?,?,?)",
                     (actor_id, incident_id, action, json.dumps(details, sort_keys=True), created_at))
