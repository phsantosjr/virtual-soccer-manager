"""
Game endpoints (RF-GAME)
"""
from django.urls import path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'', views.MatchViewSet, basename='match')
router.register(r'results', views.MatchResultViewSet, basename='match-result')

urlpatterns = router.urls

