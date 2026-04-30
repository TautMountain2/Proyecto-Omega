"""Application-level DTOs returned by use cases."""
from dataclasses import dataclass


@dataclass(frozen=True)
class AuthResult:
    """Result of a login operation."""

    ok: bool
    message: str
    token: str = ""


@dataclass(frozen=True)
class OperationResult:
    """Generic operation result used by RPC methods."""

    ok: bool
    message: str
    resource_id: str = ""
