"""gRPC servicers that adapt protobuf requests to application use cases."""
import grpc

from omegatmpro.backend.application.use_cases import AuthUseCases, MessageUseCases
from omegatmpro.backend.domain.entities import MailMessage
from omegatmpro.backend.domain.errors import AuthenticationError, ValidationError
from .generated import mensaje_pb2, mensaje_pb2_grpc


class AutenticadorServicer(mensaje_pb2_grpc.AutenticadorServicer):
    """gRPC adapter for authentication use cases."""

    def __init__(self, use_cases: AuthUseCases) -> None:
        self.use_cases = use_cases

    def Registrar(self, request, context):
        result = self.use_cases.register(request.usuario, request.contrasena)
        return mensaje_pb2.RegistroReply(status=result.ok, mensaje=result.message)

    def Autenticar(self, request, context):
        result = self.use_cases.login(request.usuario, request.contrasena)
        return mensaje_pb2.AuthenticationReply(
            status=result.ok,
            mensaje=result.message,
            token=result.token,
        )


class MensajeriaServicer(mensaje_pb2_grpc.MensajeriaServicer):
    """gRPC adapter for messaging use cases."""

    def __init__(self, use_cases: MessageUseCases) -> None:
        self.use_cases = use_cases

    @staticmethod
    def _proto_mail(mail: MailMessage):
        return mensaje_pb2.Correo(
            idCorreo=mail.id,
            remitente=mail.sender,
            destinatario=mail.recipient,
            asunto=mail.subject,
            contenido=mail.body,
            fecha=mail.created_at,
            leido=mail.is_read,
        )

    def _bandeja(self, messages: list[MailMessage]):
        reply = mensaje_pb2.BandejaReply()
        reply.correos.extend(self._proto_mail(mail) for mail in messages)
        return reply

    def _abort_expected(self, context, exc: Exception):
        if isinstance(exc, AuthenticationError):
            context.abort(grpc.StatusCode.UNAUTHENTICATED, str(exc))
        if isinstance(exc, ValidationError):
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))
        context.abort(grpc.StatusCode.FAILED_PRECONDITION, str(exc))

    def ObtenerBandejaEntrada(self, request, context):
        try:
            return self._bandeja(self.use_cases.get_inbox(request.usuario, request.token))
        except Exception as exc:
            self._abort_expected(context, exc)

    def ObtenerBandejaSalida(self, request, context):
        try:
            return self._bandeja(self.use_cases.get_outbox(request.usuario, request.token))
        except Exception as exc:
            self._abort_expected(context, exc)

    def EnviarCorreo(self, request, context):
        result = self.use_cases.send_mail(
            request.remitente,
            request.token,
            request.destinatario,
            request.asunto,
            request.contenido,
        )
        return mensaje_pb2.EnviarCorreoReply(
            exito=result.ok,
            mensaje=result.message,
            idCorreo=result.resource_id,
        )

    def Leido(self, request, context):
        result = self.use_cases.mark_read(request.usuario, request.token, request.idCorreo)
        return mensaje_pb2.OperacionReply(exito=result.ok, mensaje=result.message)

    def EliminarCorreo(self, request, context):
        mailbox = "entrada" if request.Bandeja == mensaje_pb2.ENTRADA else "salida"
        result = self.use_cases.delete_mail(request.usuario, request.token, request.idCorreo, mailbox)
        return mensaje_pb2.OperacionReply(exito=result.ok, mensaje=result.message)
