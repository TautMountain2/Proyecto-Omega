"""URL routes for the Django template frontend."""
from django.urls import path

from . import views

app_name = "web"

urlpatterns = [
    path("", views.home, name="home"),
    path("registro/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("panel/", views.dashboard, name="dashboard"),
    path("redactar/", views.compose, name="compose"),
    path("bandeja/<str:kind>/", views.mailbox, name="mailbox"),
    path("correo/<str:kind>/<str:mail_id>/", views.read_mail, name="read_mail"),
    path("correo/<str:kind>/<str:mail_id>/eliminar/", views.delete_mail, name="delete_mail"),
]
