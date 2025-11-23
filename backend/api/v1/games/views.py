"""
Game views (RF-GAME)
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from games.models import Match, MatchResult, GroupStanding
from .serializers import MatchSerializer, MatchResultSerializer, GroupStandingSerializer
from core.permissions import IsAdminOrModerator


class MatchViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Match operations (read-only for now).
    """
    queryset = Match.objects.all()
    serializer_class = MatchSerializer


class MatchResultViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Match Result operations.
    
    RF-GAME-002: Match Result Entry
    RF-GAME-007: Result Editing and Recalculation
    """
    queryset = MatchResult.objects.all()
    serializer_class = MatchResultSerializer
    permission_classes = [IsAdminOrModerator]
    
    @action(detail=False, methods=['post'], url_path='(?P<match_id>[^/.]+)/result')
    def create_result(self, request, match_id=None):
        """
        RF-GAME-002: Match Result Entry
        POST /api/v1/matches/{match_id}/result
        """
        # TODO: Implement match result creation logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)
    
    @action(detail=False, methods=['put'], url_path='(?P<match_id>[^/.]+)/result')
    def update_result(self, request, match_id=None):
        """
        RF-GAME-007: Result Editing and Recalculation
        PUT /api/v1/matches/{match_id}/result
        """
        # TODO: Implement match result update logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)


class GroupStandingViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Group Standings (read-only).
    
    RF-GAME-004: Dynamic Group Standings Display
    """
    queryset = GroupStanding.objects.all()
    serializer_class = GroupStandingSerializer

