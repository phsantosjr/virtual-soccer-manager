"""
Player endpoints
"""
from django.urls import path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'players', views.PlayerViewSet, basename='player')
router.register(r'jogadores', views.PlayerViewSet, basename='jogador')  # Alias for Portuguese

urlpatterns = router.urls

