"""Domain entities for OmegaTmPro.

The domain is intentionally small but explicit: users and emails are not Django
models, they are backend-owned business objects.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    """Registered TurboMessage user."""

    username: str
    password_hash: str


@dataclass(frozen=True)
class MailMessage:
    """Email-like message exchanged through the backend service."""

    id: str
    sender: str
    recipient: str
    subject: str
    body: str
    created_at: str
    is_read: bool
