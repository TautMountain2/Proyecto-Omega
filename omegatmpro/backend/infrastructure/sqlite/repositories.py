"""SQLite repository implementations."""
from __future__ import annotations

from sqlite3 import IntegrityError

from omegatmpro.backend.domain.entities import MailMessage
from omegatmpro.backend.domain.errors import AlreadyExistsError, MailboxFullError, NotFoundError
from omegatmpro.backend.infrastructure.security import hash_password, verify_password
from .database import SQLiteDatabase

MAX_INBOX = 5
MAX_OUTBOX = 5


class SQLiteUserRepository:
    """Persistent user repository."""

    def __init__(self, db: SQLiteDatabase) -> None:
        self.db = db

    def create(self, username: str, password: str) -> None:
        """Insert a new user with hashed password."""

        try:
            with self.db.transaction(immediate=True) as conn:
                conn.execute(
                    "INSERT INTO users(username, password_hash) VALUES (?, ?);",
                    (username, hash_password(password)),
                )
        except IntegrityError as exc:
            raise AlreadyExistsError("El usuario ya existe.") from exc

    def authenticate(self, username: str, password: str) -> bool:
        """Return True if credentials match."""

        with self.db.connect() as conn:
            row = conn.execute("SELECT password_hash FROM users WHERE username = ?;", (username,)).fetchone()
        return bool(row and verify_password(password, row["password_hash"]))

    def exists(self, username: str) -> bool:
        """Return True if user exists."""

        with self.db.connect() as conn:
            row = conn.execute("SELECT 1 FROM users WHERE username = ?;", (username,)).fetchone()
        return row is not None


class SQLiteMessageRepository:
    """Persistent mail repository with mailbox capacity checks."""

    def __init__(self, db: SQLiteDatabase) -> None:
        self.db = db

    @staticmethod
    def _to_entity(row) -> MailMessage:
        return MailMessage(
            id=str(row["id"]),
            sender=row["sender"],
            recipient=row["recipient"],
            subject=row["subject"],
            body=row["body"],
            created_at=row["created_at"],
            is_read=bool(row["is_read"]),
        )

    def send(self, sender: str, recipient: str, subject: str, body: str) -> str:
        """Atomically validate users/capacity and insert a mail."""

        with self.db.transaction(immediate=True) as conn:
            if conn.execute("SELECT 1 FROM users WHERE username = ?;", (recipient,)).fetchone() is None:
                raise NotFoundError("El usuario destinatario no existe.")
            inbox_count = conn.execute(
                "SELECT COUNT(*) AS c FROM mails WHERE recipient = ? AND deleted_from_inbox = 0;",
                (recipient,),
            ).fetchone()["c"]
            if inbox_count >= MAX_INBOX:
                raise MailboxFullError("La bandeja de entrada del receptor está llena.")
            outbox_count = conn.execute(
                "SELECT COUNT(*) AS c FROM mails WHERE sender = ? AND deleted_from_outbox = 0;",
                (sender,),
            ).fetchone()["c"]
            if outbox_count >= MAX_OUTBOX:
                raise MailboxFullError("Tu bandeja de salida está llena; elimina un correo para liberar espacio.")
            cur = conn.execute(
                """
                INSERT INTO mails(sender, recipient, subject, body)
                VALUES (?, ?, ?, ?);
                """,
                (sender, recipient, subject, body),
            )
            return str(cur.lastrowid)

    def inbox(self, username: str) -> list[MailMessage]:
        """Return active inbox messages, newest first."""

        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, sender, recipient, subject, body, created_at, is_read
                FROM mails
                WHERE recipient = ? AND deleted_from_inbox = 0
                ORDER BY datetime(created_at) DESC, id DESC
                LIMIT ?;
                """,
                (username, MAX_INBOX),
            ).fetchall()
        return [self._to_entity(row) for row in rows]

    def outbox(self, username: str) -> list[MailMessage]:
        """Return active outbox messages, newest first."""

        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, sender, recipient, subject, body, created_at, is_read
                FROM mails
                WHERE sender = ? AND deleted_from_outbox = 0
                ORDER BY datetime(created_at) DESC, id DESC
                LIMIT ?;
                """,
                (username, MAX_OUTBOX),
            ).fetchall()
        return [self._to_entity(row) for row in rows]

    def mark_read(self, username: str, mail_id: str) -> None:
        """Mark as read only if the requester is the recipient."""

        with self.db.transaction(immediate=True) as conn:
            cur = conn.execute(
                """
                UPDATE mails
                SET is_read = 1
                WHERE id = ? AND recipient = ? AND deleted_from_inbox = 0;
                """,
                (mail_id, username),
            )
            if cur.rowcount == 0:
                raise NotFoundError("El correo no existe en tu bandeja de entrada.")

    def delete_from_mailbox(self, username: str, mail_id: str, mailbox: str) -> None:
        """Soft-delete mail from inbox or outbox. Physically remove once both sides deleted."""

        if mailbox not in {"entrada", "salida"}:
            raise NotFoundError("Bandeja no válida.")
        if mailbox == "entrada":
            column, owner_col = "deleted_from_inbox", "recipient"
        else:
            column, owner_col = "deleted_from_outbox", "sender"
        with self.db.transaction(immediate=True) as conn:
            cur = conn.execute(
                f"UPDATE mails SET {column} = 1 WHERE id = ? AND {owner_col} = ?;",
                (mail_id, username),
            )
            if cur.rowcount == 0:
                raise NotFoundError("El correo no existe en la bandeja seleccionada.")
            conn.execute(
                "DELETE FROM mails WHERE id = ? AND deleted_from_inbox = 1 AND deleted_from_outbox = 1;",
                (mail_id,),
            )
