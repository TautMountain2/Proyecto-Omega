"""Business use cases for OmegaTmPro."""
from omegatmpro.backend.application.dtos import AuthResult, OperationResult
from omegatmpro.backend.application.ports import MessageRepositoryPort, SessionManagerPort, UserRepositoryPort
from omegatmpro.backend.domain.errors import AuthenticationError, OmegaError
from omegatmpro.backend.domain.validators import validate_mail, validate_password, validate_username


class AuthUseCases:
    """Registration and login use cases."""

    def __init__(self, users: UserRepositoryPort, sessions: SessionManagerPort) -> None:
        self.users = users
        self.sessions = sessions

    def register(self, username: str, password: str) -> OperationResult:
        """Register a persistent user."""

        try:
            clean_user = validate_username(username)
            clean_password = validate_password(password)
            self.users.create(clean_user, clean_password)
            return OperationResult(True, "Usuario registrado correctamente.")
        except OmegaError as exc:
            return OperationResult(False, str(exc))

    def login(self, username: str, password: str) -> AuthResult:
        """Authenticate user and issue a backend token."""

        try:
            clean_user = validate_username(username)
            if not self.users.authenticate(clean_user, password or ""):
                raise AuthenticationError("Credenciales inválidas.")
            token = self.sessions.issue(clean_user)
            return AuthResult(True, "Autenticado.", token)
        except OmegaError as exc:
            return AuthResult(False, str(exc), "")


class MessageUseCases:
    """Email-like messaging use cases."""

    def __init__(
        self,
        users: UserRepositoryPort,
        messages: MessageRepositoryPort,
        sessions: SessionManagerPort,
    ) -> None:
        self.users = users
        self.messages = messages
        self.sessions = sessions

    def _ensure_session(self, username: str, token: str) -> str:
        clean_user = validate_username(username)
        if not self.sessions.validate(token, clean_user):
            raise AuthenticationError("Token inválido o sesión expirada.")
        return clean_user

    def send_mail(self, sender: str, token: str, recipient: str, subject: str, body: str) -> OperationResult:
        """Send a mail if users exist and both mailbox capacities allow it."""

        try:
            clean_sender = self._ensure_session(sender, token)
            clean_recipient = validate_username(recipient)
            clean_subject, clean_body = validate_mail(subject, body)
            mail_id = self.messages.send(clean_sender, clean_recipient, clean_subject, clean_body)
            return OperationResult(True, "Correo enviado correctamente.", mail_id)
        except OmegaError as exc:
            return OperationResult(False, str(exc), "")

    def get_inbox(self, username: str, token: str):
        """Return active inbox messages."""

        clean_user = self._ensure_session(username, token)
        return self.messages.inbox(clean_user)

    def get_outbox(self, username: str, token: str):
        """Return active outbox messages."""

        clean_user = self._ensure_session(username, token)
        return self.messages.outbox(clean_user)

    def mark_read(self, username: str, token: str, mail_id: str) -> OperationResult:
        """Mark a receiver-owned mail as read."""

        try:
            clean_user = self._ensure_session(username, token)
            self.messages.mark_read(clean_user, mail_id)
            return OperationResult(True, "Correo marcado como leído.")
        except OmegaError as exc:
            return OperationResult(False, str(exc))

    def delete_mail(self, username: str, token: str, mail_id: str, mailbox: str) -> OperationResult:
        """Delete a mail from inbox or outbox view."""

        try:
            clean_user = self._ensure_session(username, token)
            self.messages.delete_from_mailbox(clean_user, mail_id, mailbox)
            return OperationResult(True, "Correo eliminado correctamente.")
        except OmegaError as exc:
            return OperationResult(False, str(exc))
