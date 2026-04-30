"""Django app metadata for the web frontend."""
from django.apps import AppConfig


class WebConfig(AppConfig):
    """Frontend adapter app for Django templates and gRPC calls."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "web"
