"""
Championship endpoints (RF-CAMP)
Includes nested endpoints for participants and games related to championships.
"""
from django.urls import path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'', views.ChampionshipViewSet, basename='championship')

urlpatterns = router.urls + [
    path('<uuid:championship_id>/participants/<int:participant_id>/', views.delete_participant, name='championship-participant-delete'),
]

