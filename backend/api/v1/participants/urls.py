"""
Participant endpoints (RF-PART)
These endpoints are nested under championships in the main URL structure.
"""
from django.urls import path

# TODO: Import views when implemented
# from . import views

urlpatterns = [
    # RF-PART-001: Add Participant and Assign Rank
    # POST /api/v1/championships/{id}/participants
    # path('', views.ParticipantCreateView.as_view(), name='participant-create'),
    
    # Note: Other participant-related endpoints (draw-groups, groups) are handled
    # directly in championships/urls.py since they are championship-specific actions
]

