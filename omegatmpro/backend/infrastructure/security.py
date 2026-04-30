"""Security utilities for password hashing and session tokens."""
from __future__ import annotations

from dataclasses import dataclass
import base64
import hashlib
import hmac
import os
import secrets
import threading
import time


PBKDF2_ITERATIONS = 260_000


def hash_password(password: str) -> str:
    """Return a salted PBKDF2 password hash string."""

    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return "pbkdf2_sha256${}${}${}".format(
        PBKDF2_ITERATIONS,
        base64.b64encode(salt).decode("ascii"),
        base64.b64encode(digest).decode("ascii"),
    )


def verify_password(password: str, encoded: str) -> bool:
    """Verify plaintext password against an encoded PBKDF2 hash."""

    try:
        algorithm, iterations, salt_b64, digest_b64 = encoded.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        salt = base64.b64decode(salt_b64)
        expected = base64.b64decode(digest_b64)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(iterations))
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


@dataclass
class SessionRecord:
    """In-memory backend session record."""

    username: str
    expires_at: float


class InMemorySessionManager:
    """Thread-safe token session manager for the gRPC backend process."""

    def __init__(self, ttl_seconds: int = 7200) -> None:
        self.ttl_seconds = ttl_seconds
        self._sessions: dict[str, SessionRecord] = {}
        self._lock = threading.RLock()

    def issue(self, username: str) -> str:
        """Issue a new opaque session token."""

        token = secrets.token_urlsafe(32)
        with self._lock:
            self._sessions[token] = SessionRecord(username=username, expires_at=time.time() + self.ttl_seconds)
        return token

    def validate(self, token: str, username: str) -> bool:
        """Validate that token belongs to username and has not expired."""

        with self._lock:
            record = self._sessions.get(token or "")
            if record is None:
                return False
            if record.expires_at < time.time():
                self._sessions.pop(token, None)
                return False
            return record.username == username
