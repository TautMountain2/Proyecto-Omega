"""Runtime configuration for the backend process."""
from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True)
class BackendSettings:
    """Configuration values read from environment variables."""

    host: str = os.getenv("OMEGATM_GRPC_HOST", "127.0.0.1")
    port: int = int(os.getenv("OMEGATM_GRPC_PORT", "50051"))
    database_path: Path = Path(os.getenv("OMEGATM_DB_PATH", "data/omegatmpro.sqlite3"))
    max_workers: int = int(os.getenv("OMEGATM_GRPC_WORKERS", "20"))
    session_ttl_seconds: int = int(os.getenv("OMEGATM_SESSION_TTL_SECONDS", "7200"))

    @property
    def bind_address(self) -> str:
        """Return the host:port string used by grpc.server.add_insecure_port."""

        return f"{self.host}:{self.port}"


def load_settings() -> BackendSettings:
    """Return backend settings."""

    settings = BackendSettings()
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    return settings
