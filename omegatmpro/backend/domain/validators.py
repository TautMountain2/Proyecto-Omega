"""Validation helpers for domain input."""
import re

from .errors import ValidationError

USERNAME_RE = re.compile(r"^[A-Za-z0-9]{3,32}$")
MAX_SUBJECT_LENGTH = 120
MAX_BODY_LENGTH = 4000


def validate_username(username: str) -> str:
    """Validate and normalize an alphanumeric username."""

    value = (username or "").strip()
    if not USERNAME_RE.fullmatch(value):
        raise ValidationError("El usuario debe ser alfanumérico y tener entre 3 y 32 caracteres.")
    return value


def validate_password(password: str) -> str:
    """Validate basic password length without storing plaintext."""

    if len(password or "") < 8:
        raise ValidationError("La contraseña debe tener al menos 8 caracteres.")
    return password


def validate_mail(subject: str, body: str) -> tuple[str, str]:
    """Validate an outgoing mail payload."""

    clean_subject = (subject or "").strip()
    clean_body = (body or "").strip()
    if not clean_subject:
        raise ValidationError("El asunto es obligatorio.")
    if not clean_body:
        raise ValidationError("El cuerpo del mensaje es obligatorio.")
    if len(clean_subject) > MAX_SUBJECT_LENGTH:
        raise ValidationError(f"El asunto no puede exceder {MAX_SUBJECT_LENGTH} caracteres.")
    if len(clean_body) > MAX_BODY_LENGTH:
        raise ValidationError(f"El mensaje no puede exceder {MAX_BODY_LENGTH} caracteres.")
    return clean_subject, clean_body
