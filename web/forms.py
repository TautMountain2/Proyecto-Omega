"""Plain Django forms used by the frontend adapter.

No ModelForm is used because the project statement forbids using Django models
for TurboMessage users and emails.
"""
from django import forms


class LoginForm(forms.Form):
    """Collects login credentials before calling the gRPC backend."""

    usuario = forms.CharField(max_length=32, label="Usuario")
    contrasena = forms.CharField(max_length=128, label="Contraseña", widget=forms.PasswordInput)


class RegisterForm(forms.Form):
    """Collects a new user account request."""

    usuario = forms.CharField(
        max_length=32,
        label="Usuario alfanumérico",
        help_text="Usa 3 a 32 caracteres: letras y números.",
    )
    contrasena = forms.CharField(max_length=128, label="Contraseña", widget=forms.PasswordInput)
    confirmar = forms.CharField(max_length=128, label="Confirmar contraseña", widget=forms.PasswordInput)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("contrasena") != cleaned.get("confirmar"):
            raise forms.ValidationError("Las contraseñas no coinciden.")
        return cleaned


class ComposeForm(forms.Form):
    """Collects the email fields displayed in the web compose form."""

    destinatario = forms.CharField(max_length=32, label="Para")
    asunto = forms.CharField(max_length=120, label="Asunto")
    contenido = forms.CharField(label="Mensaje", widget=forms.Textarea(attrs={"rows": 9}))
