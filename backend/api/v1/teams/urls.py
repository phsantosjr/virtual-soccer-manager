"""
Team endpoints
"""
from django.urls import path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'', views.TeamFC25ViewSet, basename='team')

urlpatterns = router.urls

