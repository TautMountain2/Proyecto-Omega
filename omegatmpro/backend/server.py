"""Bootstrap for the OmegaTmPro gRPC backend server."""
from concurrent import futures
import logging

import grpc

from omegatmpro.backend.application.use_cases import AuthUseCases, MessageUseCases
from omegatmpro.backend.config import load_settings
from omegatmpro.backend.infrastructure.security import InMemorySessionManager
from omegatmpro.backend.infrastructure.sqlite.database import SQLiteDatabase
from omegatmpro.backend.infrastructure.sqlite.repositories import SQLiteMessageRepository, SQLiteUserRepository
from omegatmpro.backend.interfaces.grpc.generated import mensaje_pb2_grpc
from omegatmpro.backend.interfaces.grpc.servicers import AutenticadorServicer, MensajeriaServicer


def build_server() -> grpc.Server:
    """Build and configure the gRPC server with all dependencies wired."""

    settings = load_settings()
    database = SQLiteDatabase(settings.database_path)
    database.initialize()

    users = SQLiteUserRepository(database)
    messages = SQLiteMessageRepository(database)
    sessions = InMemorySessionManager(ttl_seconds=settings.session_ttl_seconds)

    auth_use_cases = AuthUseCases(users=users, sessions=sessions)
    message_use_cases = MessageUseCases(users=users, messages=messages, sessions=sessions)

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=settings.max_workers))
    mensaje_pb2_grpc.add_AutenticadorServicer_to_server(AutenticadorServicer(auth_use_cases), server)
    mensaje_pb2_grpc.add_MensajeriaServicer_to_server(MensajeriaServicer(message_use_cases), server)
    server.add_insecure_port(settings.bind_address)
    return server


def main() -> None:
    """Run the blocking backend process."""

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    settings = load_settings()
    server = build_server()
    server.start()
    logging.info("OmegaTmPro gRPC backend escuchando en %s", settings.bind_address)
    server.wait_for_termination()
