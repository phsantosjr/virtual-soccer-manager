"""
Player views
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated

from participants.models import Player
from .serializers import PlayerSerializer, PlayerCreateSerializer
from core.permissions import IsAdminOrModerator


class PlayerViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Player operations.
    
    RF-AUTH-005: Cadastro de Jogador Pelo Admin/Moderador
    RF-PART-003: Player Avatar Upload
    """
    serializer_class = PlayerSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return queryset for Player model."""
        return Player.objects.all()
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        For write operations (create, update, delete, avatar), requires ADMIN or MODERATOR.
        For read operations (list, retrieve), requires authentication only.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'avatar']:
            permission_classes = [IsAdminOrModerator]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    @action(detail=True, methods=['post'], parser_classes=[MultiPartParser, FormParser])
    def avatar(self, request, pk=None):
        """
        RF-PART-003: Player Avatar Upload
        POST /api/v1/players/{player_id}/avatar
        """
        # TODO: Implement avatar upload logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)

