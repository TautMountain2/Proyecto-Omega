"""Django views for OmegaTmPro.

Each view is a presentation adapter: validate form shape, call gRPC, and render a
Django template. Business invariants remain in the backend.
"""
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
import grpc

from .decorators import session_required
from .forms import ComposeForm, LoginForm, RegisterForm
from .grpc_client import OmegaGrpcClient, find_mail


def _client() -> OmegaGrpcClient:
    """Factory kept small for simple future testing or dependency injection."""

    return OmegaGrpcClient()


def home(request):
    """Landing page."""

    if request.session.get("usuario") and request.session.get("token"):
        return redirect("web:dashboard")
    return render(request, "web/home.html")


def register(request):
    """Register a user through the gRPC backend."""

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        result = _client().register(form.cleaned_data["usuario"], form.cleaned_data["contrasena"])
        if result.ok:
            messages.success(request, result.message)
            return redirect("web:login")
        messages.error(request, result.message)
    return render(request, "web/register.html", {"form": form})


def login_view(request):
    """Authenticate using the backend and store the returned token in a signed cookie session."""

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        result, token = _client().login(form.cleaned_data["usuario"], form.cleaned_data["contrasena"])
        if result.ok:
            request.session["usuario"] = form.cleaned_data["usuario"]
            request.session["token"] = token
            messages.success(request, "Sesión iniciada correctamente.")
            return redirect("web:dashboard")
        messages.error(request, result.message)
    return render(request, "web/login.html", {"form": form})


def logout_view(request):
    """Clear the frontend session."""

    request.session.flush()
    messages.info(request, "Sesión cerrada.")
    return redirect("web:home")


@session_required
def dashboard(request):
    """Show mailbox summary cards."""

    username = request.session["usuario"]
    token = request.session["token"]
    inbox = []
    outbox = []
    try:
        client = _client()
        inbox = client.inbox(username, token)
        outbox = client.outbox(username, token)
    except grpc.RpcError as exc:
        messages.error(request, f"No se pudo leer el backend gRPC: {exc.details()}")
    unread = sum(1 for mail in inbox if not mail.leido)
    return render(
        request,
        "web/dashboard.html",
        {"inbox_count": len(inbox), "outbox_count": len(outbox), "unread_count": unread},
    )


@session_required
def mailbox(request, kind: str):
    """Render inbox or outbox."""

    if kind not in {"entrada", "salida"}:
        messages.error(request, "Bandeja no válida.")
        return redirect("web:dashboard")
    username = request.session["usuario"]
    token = request.session["token"]
    emails = []
    try:
        client = _client()
        emails = client.inbox(username, token) if kind == "entrada" else client.outbox(username, token)
    except grpc.RpcError as exc:
        messages.error(request, f"No se pudo obtener la bandeja: {exc.details()}")
    return render(request, "web/mailbox.html", {"kind": kind, "emails": emails})


@session_required
def read_mail(request, kind: str, mail_id: str):
    """Open a message and mark inbox mail as read only through the backend RPC."""

    if kind not in {"entrada", "salida"}:
        messages.error(request, "Bandeja no válida.")
        return redirect("web:dashboard")
    username = request.session["usuario"]
    token = request.session["token"]
    try:
        client = _client()
        emails = client.inbox(username, token) if kind == "entrada" else client.outbox(username, token)
        mail = find_mail(emails, mail_id)
        if mail is None:
            messages.error(request, "El correo no existe en esta bandeja.")
            return redirect("web:mailbox", kind=kind)
        if kind == "entrada" and not mail.leido:
            client.mark_read(username, token, mail_id)
            emails = client.inbox(username, token)
            mail = find_mail(emails, mail_id) or mail
    except grpc.RpcError as exc:
        messages.error(request, f"No se pudo abrir el correo: {exc.details()}")
        return redirect("web:mailbox", kind=kind)
    return render(request, "web/read_mail.html", {"kind": kind, "mail": mail})


@session_required
def compose(request):
    """Compose and send an email through the backend service."""

    form = ComposeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        username = request.session["usuario"]
        token = request.session["token"]
        result = _client().send_mail(
            sender=username,
            token=token,
            recipient=form.cleaned_data["destinatario"],
            subject=form.cleaned_data["asunto"],
            body=form.cleaned_data["contenido"],
        )
        if result.ok:
            messages.success(request, result.message)
            return redirect("web:mailbox", kind="salida")
        messages.error(request, result.message)
    return render(request, "web/compose.html", {"form": form})


@session_required
@require_POST
def delete_mail(request, kind: str, mail_id: str):
    """Delete a mail from the selected mailbox via gRPC."""

    if kind not in {"entrada", "salida"}:
        messages.error(request, "Bandeja no válida.")
        return redirect("web:dashboard")
    result = _client().delete_mail(request.session["usuario"], request.session["token"], mail_id, kind)
    if result.ok:
        messages.success(request, result.message)
    else:
        messages.error(request, result.message)
    return redirect("web:mailbox", kind=kind)
