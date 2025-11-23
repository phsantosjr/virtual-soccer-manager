"""
Participant views (RF-PART)
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from participants.models import Player, SelectedTeam, ChampionshipGroup
from .serializers import ParticipantSerializer, ChampionshipGroupSerializer
from core.permissions import IsAdminOrModerator


class ParticipantViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Participant operations.
    """
    queryset = Player.objects.all()
    serializer_class = ParticipantSerializer
    permission_classes = [IsAdminOrModerator]


class ChampionshipGroupViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Championship Groups (read-only).
    
    RF-PART-007: Display Groups
    """
    queryset = ChampionshipGroup.objects.all()
    serializer_class = ChampionshipGroupSerializer

