"""
Team views
"""
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q

from championships.models import TeamFC25
from .serializers import TeamFC25Serializer


class TeamFC25ViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for TeamFC25 operations (read-only).
    """
    queryset = TeamFC25.objects.all()
    serializer_class = TeamFC25Serializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Filter teams based on query parameters.
        Supports filtering by:
        - type: CLUB or NATIONAL_TEAM
        - country: country code or name
        - search: search by team name
        """
        queryset = TeamFC25.objects.select_related('country').all()
        
        # Filter by type
        team_type = self.request.query_params.get('type', None)
        if team_type:
            queryset = queryset.filter(type=team_type)
        
        # Filter by country
        country = self.request.query_params.get('country', None)
        if country:
            queryset = queryset.filter(
                Q(country__country_code__iexact=country) | 
                Q(country__name__icontains=country)
            )
        
        # Search by name
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(name__icontains=search)
        
        return queryset.order_by('name')

