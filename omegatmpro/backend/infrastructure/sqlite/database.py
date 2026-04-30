"""SQLite database adapter.

The adapter centralizes pragmas, schema creation and transaction behavior. It is
not exposed to Django; only the backend process uses it.
"""
from contextlib import contextmanager
from pathlib import Path
import sqlite3
import threading
from typing import Iterator


class SQLiteDatabase:
    """Small SQLite connection factory with write transaction locking."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._write_lock = threading.RLock()

    def connect(self) -> sqlite3.Connection:
        """Create a configured SQLite connection."""

        conn = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA busy_timeout = 5000;")
        return conn

    def initialize(self) -> None:
        """Create required tables and indexes."""

        with self.connect() as conn:
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("PRAGMA synchronous = NORMAL;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS mails (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sender TEXT NOT NULL REFERENCES users(username),
                    recipient TEXT NOT NULL REFERENCES users(username),
                    subject TEXT NOT NULL,
                    body TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    is_read INTEGER NOT NULL DEFAULT 0,
                    deleted_from_inbox INTEGER NOT NULL DEFAULT 0,
                    deleted_from_outbox INTEGER NOT NULL DEFAULT 0
                );
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_mails_recipient ON mails(recipient, deleted_from_inbox, created_at);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_mails_sender ON mails(sender, deleted_from_outbox, created_at);")

    @contextmanager
    def transaction(self, immediate: bool = False) -> Iterator[sqlite3.Connection]:
        """Run statements in a transaction.

        `immediate=True` acquires SQLite's write lock at the start. This is used
        by send/delete/read flows where mailbox counts and writes must be atomic.
        """

        with self._write_lock:
            conn = self.connect()
            try:
                conn.execute("BEGIN IMMEDIATE;" if immediate else "BEGIN;")
                yield conn
                conn.execute("COMMIT;")
            except Exception:
                conn.execute("ROLLBACK;")
                raise
            finally:
                conn.close()
