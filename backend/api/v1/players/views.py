"""
Player views
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser

from participants.models import Player
from .serializers import PlayerSerializer, PlayerCreateSerializer


class PlayerViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Player operations.
    
    RF-AUTH-005: Cadastro de Jogador Pelo Admin/Moderador
    RF-PART-003: Player Avatar Upload
    """
    serializer_class = PlayerSerializer
    # permission_classes = [IsAdminOrModerator]
    
    def get_queryset(self):
        """Return queryset for Player model."""
        return Player.objects.all()
    
    @action(detail=True, methods=['post'], parser_classes=[MultiPartParser, FormParser])
    def avatar(self, request, pk=None):
        """
        RF-PART-003: Player Avatar Upload
        POST /api/v1/players/{player_id}/avatar
        """
        # TODO: Implement avatar upload logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)

