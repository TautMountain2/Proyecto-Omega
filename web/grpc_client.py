"""Small synchronous gRPC client used by Django views.

The frontend adapter intentionally remains thin. It does not duplicate business
rules; it forwards requests to the backend and translates transport errors into
user-friendly messages.
"""
from dataclasses import dataclass
from typing import Iterable

import grpc
from django.conf import settings

from omegatmpro.backend.interfaces.grpc.generated import mensaje_pb2, mensaje_pb2_grpc


@dataclass(frozen=True)
class GrpcResult:
    """Transport-level wrapper for user-facing view logic."""

    ok: bool
    message: str = ""


class OmegaGrpcClient:
    """Typed client facade for Autenticador and Mensajeria services."""

    def __init__(self, target: str | None = None) -> None:
        self.target = target or settings.OMEGATM_GRPC_TARGET
        self.channel = grpc.insecure_channel(self.target)
        self.auth = mensaje_pb2_grpc.AutenticadorStub(self.channel)
        self.mail = mensaje_pb2_grpc.MensajeriaStub(self.channel)

    def register(self, username: str, password: str) -> GrpcResult:
        try:
            reply = self.auth.Registrar(
                mensaje_pb2.AuthenticationRequest(usuario=username, contrasena=password), timeout=5
            )
            return GrpcResult(bool(reply.status), reply.mensaje)
        except grpc.RpcError as exc:
            return GrpcResult(False, f"No se pudo contactar al backend gRPC: {exc.details()}")

    def login(self, username: str, password: str) -> tuple[GrpcResult, str]:
        try:
            reply = self.auth.Autenticar(
                mensaje_pb2.AuthenticationRequest(usuario=username, contrasena=password), timeout=5
            )
            return GrpcResult(bool(reply.status), reply.mensaje), reply.token
        except grpc.RpcError as exc:
            return GrpcResult(False, f"No se pudo contactar al backend gRPC: {exc.details()}"), ""

    def inbox(self, username: str, token: str) -> list:
        reply = self.mail.ObtenerBandejaEntrada(
            mensaje_pb2.UserRequest(usuario=username, token=token), timeout=5
        )
        return list(reply.correos)

    def outbox(self, username: str, token: str) -> list:
        reply = self.mail.ObtenerBandejaSalida(
            mensaje_pb2.UserRequest(usuario=username, token=token), timeout=5
        )
        return list(reply.correos)

    def send_mail(self, sender: str, token: str, recipient: str, subject: str, body: str) -> GrpcResult:
        try:
            reply = self.mail.EnviarCorreo(
                mensaje_pb2.CorreoNuevo(
                    remitente=sender,
                    destinatario=recipient,
                    asunto=subject,
                    contenido=body,
                    token=token,
                ),
                timeout=5,
            )
            return GrpcResult(bool(reply.exito), reply.mensaje)
        except grpc.RpcError as exc:
            return GrpcResult(False, f"Error gRPC al enviar: {exc.details()}")

    def mark_read(self, username: str, token: str, mail_id: str) -> GrpcResult:
        try:
            reply = self.mail.Leido(
                mensaje_pb2.LeidoRequest(usuario=username, token=token, idCorreo=mail_id), timeout=5
            )
            return GrpcResult(bool(reply.exito), reply.mensaje)
        except grpc.RpcError as exc:
            return GrpcResult(False, f"Error gRPC al marcar como leído: {exc.details()}")

    def delete_mail(self, username: str, token: str, mail_id: str, kind: str) -> GrpcResult:
        tipo = mensaje_pb2.ENTRADA if kind == "entrada" else mensaje_pb2.SALIDA
        try:
            reply = self.mail.EliminarCorreo(
                mensaje_pb2.EliminarRequest(
                    usuario=username, token=token, idCorreo=mail_id, Bandeja=tipo
                ),
                timeout=5,
            )
            return GrpcResult(bool(reply.exito), reply.mensaje)
        except grpc.RpcError as exc:
            return GrpcResult(False, f"Error gRPC al eliminar: {exc.details()}")


def find_mail(messages: Iterable, mail_id: str):
    """Return a protobuf email message by id from an iterable."""

    for mail in messages:
        if str(mail.idCorreo) == str(mail_id):
            return mail
    return None
