"""
Participant views (RF-PART)
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from participants.models import Player, SelectedTeam, ChampionshipGroup
from .serializers import ParticipantSerializer, ChampionshipGroupSerializer
from core.permissions import IsAdminOrModerator


class ParticipantViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Participant operations.
    """
    queryset = Player.objects.all()
    serializer_class = ParticipantSerializer
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        For write operations (create, update, delete), requires ADMIN or MODERATOR.
        For read operations (list, retrieve), requires authentication only.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAdminOrModerator]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]


class ChampionshipGroupViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Championship Groups (read-only).
    
    RF-PART-007: Display Groups
    """
    queryset = ChampionshipGroup.objects.all()
    serializer_class = ChampionshipGroupSerializer
    permission_classes = [IsAuthenticated]

