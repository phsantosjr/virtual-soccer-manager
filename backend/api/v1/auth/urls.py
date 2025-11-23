"""
Authentication endpoints (RF-AUTH)
"""
from django.urls import path
from . import views

urlpatterns = [
    # RF-AUTH-007: Associação de Conta (Jogador Login)
    path('link-account/', views.AuthView.as_view(), name='link-account'),
]

