"""
Profile views
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated

from core.models import User
from .serializers import ProfileSerializer


class ProfileViewSet(viewsets.GenericViewSet):
    """
    ViewSet for User Profile operations.
    
    RF-AUTH-008: Upload Avatar (Player Profile)
    """
    queryset = User.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['put'], parser_classes=[MultiPartParser, FormParser])
    def avatar(self, request):
        """
        RF-AUTH-008: Upload Avatar (Player Profile)
        PUT /api/v1/perfil/avatar
        """
        # TODO: Implement profile avatar upload logic
        # Must ensure user can only update their own profile
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)

