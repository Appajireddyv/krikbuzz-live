from django.urls import path
from core import views

urlpatterns = [
    path("api/health", views.health),
    path("api/auth/signup", views.signup),
    path("api/auth/login", views.login),
]