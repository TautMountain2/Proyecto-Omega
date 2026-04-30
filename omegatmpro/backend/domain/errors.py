"""Domain-specific exceptions."""


class OmegaError(Exception):
    """Base class for expected application errors."""


class ValidationError(OmegaError):
    """Raised when input violates domain rules."""


class AlreadyExistsError(OmegaError):
    """Raised when attempting to create a duplicated resource."""


class AuthenticationError(OmegaError):
    """Raised when authentication or authorization fails."""


class NotFoundError(OmegaError):
    """Raised when a requested resource does not exist."""


class MailboxFullError(OmegaError):
    """Raised when an inbox or outbox has reached its active capacity."""
