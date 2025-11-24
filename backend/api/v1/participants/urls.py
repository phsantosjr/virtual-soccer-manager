"""
Participant endpoints (RF-PART)
"""
from django.urls import path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'', views.ParticipantViewSet, basename='participant')
router.register(r'groups', views.ChampionshipGroupViewSet, basename='championship-group')

urlpatterns = router.urls

