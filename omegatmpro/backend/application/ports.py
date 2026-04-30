"""Ports used by the application layer."""
from typing import Protocol

from omegatmpro.backend.domain.entities import MailMessage


class SessionManagerPort(Protocol):
    """Session behavior required by use cases."""

    def issue(self, username: str) -> str: ...

    def validate(self, token: str, username: str) -> bool: ...


class UserRepositoryPort(Protocol):
    """User persistence behavior required by use cases."""

    def create(self, username: str, password: str) -> None: ...

    def authenticate(self, username: str, password: str) -> bool: ...

    def exists(self, username: str) -> bool: ...


class MessageRepositoryPort(Protocol):
    """Email persistence behavior required by use cases."""

    def send(self, sender: str, recipient: str, subject: str, body: str) -> str: ...

    def inbox(self, username: str) -> list[MailMessage]: ...

    def outbox(self, username: str) -> list[MailMessage]: ...

    def mark_read(self, username: str, mail_id: str) -> None: ...

    def delete_from_mailbox(self, username: str, mail_id: str, mailbox: str) -> None: ...
