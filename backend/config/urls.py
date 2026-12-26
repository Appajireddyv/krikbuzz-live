from django.urls import path
from core import views

urlpatterns = [
    path("api/health", views.health),
    path("api/auth/signup", views.signup),
    path("api/auth/login", views.login),
    path("api/matches/<slug:match_id>/simulate", views.simulate),
    path("api/matches", views.matches),
    path("api/matches/<slug:match_id>/balls", views.balls),
    path("api/matches/<slug:match_id>/predictions", views.predictions),
    path("api/matches/<slug:match_id>/leaderboard", views.match_leaderboard),
    path("api/matches/<slug:match_id>/chat", views.chat),
    path("api/matches/<slug:match_id>/ask", views.ask),
]