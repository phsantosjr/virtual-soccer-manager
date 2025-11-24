"""
Championship views (RF-CAMP)
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q

from championships.models import Championship, ChampionshipModerator, ChampionshipType
from participants.models import SelectedTeam, Player
from core.models import UserRole
from .serializers import ChampionshipSerializer, ChampionshipTypeSerializer
from core.permissions import IsAdminOrModerator


class ChampionshipViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Championship CRUD operations.
    
    RF-CAMP-001: Create New Championship
    RF-CAMP-003: Edit Championship Configuration
    RF-CAMP-004: Delete Championship
    RF-CAMP-006: View Championship List
    """
    queryset = Championship.objects.all()
    serializer_class = ChampionshipSerializer
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        For write operations (create, update, delete, finish), requires ADMIN or MODERATOR.
        For read operations (list, retrieve), requires authentication only.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'finish']:
            permission_classes = [IsAdminOrModerator]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """
        Filter championships based on user role.
        Note: All statuses (DRAFT, REGISTRATION, IN_PROGRESS, FINISHED) are included.
        
        - ADMIN: championships where user is admin (all statuses)
        - MODERATOR: championships where user is moderator or admin (all statuses)
        - PLAYER: championships where user is a participant (all statuses)
        """
        import logging
        logger = logging.getLogger(__name__)
        
        user = self.request.user
        
        if not user or not user.is_authenticated:
            return Championship.objects.none()
        
        if user.role == UserRole.ADMIN:
            # Admin sees all championships they created (all statuses including DRAFT)
            # Also include championships without admin (legacy data that needs to be fixed)
            queryset = Championship.objects.filter(
                Q(admin=user) | Q(admin__isnull=True)
            ).order_by('-created_at')
            
            # Debug: Log total championships for this admin
            total_count = queryset.count()
            draft_count = queryset.filter(status='DRAFT').count()
            with_admin = queryset.filter(admin=user).count()
            without_admin = queryset.filter(admin__isnull=True).count()
            
            logger.info(
                f'Admin {user.id} ({user.email}): Total: {total_count}, '
                f'DRAFT: {draft_count}, With admin: {with_admin}, Without admin: {without_admin}'
            )
            
            return queryset
        
        elif user.role == UserRole.MODERATOR:
            # Moderator sees championships where they are moderator or admin (all statuses)
            moderated_championship_ids = ChampionshipModerator.objects.filter(
                moderator=user,
                is_active=True
            ).values_list('championship_id', flat=True)
            
            return Championship.objects.filter(
                Q(admin=user) | Q(id__in=moderated_championship_ids)
            ).order_by('-created_at')
        
        elif user.role == UserRole.PLAYER:
            # Player sees championships where they are participants (all statuses)
            # Get player profiles for this user
            player_ids = Player.objects.filter(user=user).values_list('id', flat=True)
            
            # Get championships where user has selected teams
            championship_ids = SelectedTeam.objects.filter(
                player_id__in=player_ids
            ).values_list('championship_id', flat=True).distinct()
            
            return Championship.objects.filter(id__in=championship_ids).order_by('-created_at')
        
        # Default: return empty queryset
        return Championship.objects.none()
    
    @action(detail=False, methods=['get'])
    def types(self, request):
        """
        Get list of available championship types.
        GET /api/v1/championships/types/
        """
        types = ChampionshipType.objects.all()
        serializer = ChampionshipTypeSerializer(types, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def moderators(self, request, pk=None):
        """
        RF-CAMP-005: Invite and Manage Moderators
        POST /api/v1/championships/{id}/moderators
        """
        # TODO: Implement moderator invitation logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)
    
    @action(detail=True, methods=['get'])
    def available_teams(self, request, pk=None):
        """
        RF-CAMP-007: Filter Available Teams by Eligibility Rule
        GET /api/v1/championships/{championship_id}/available-teams
        """
        # TODO: Implement available teams filtering logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)
    
    @action(detail=True, methods=['post'])
    def participants(self, request, pk=None):
        """
        RF-PART-001: Add Participant and Assign Rank
        POST /api/v1/championships/{id}/participants
        """
        from championships.models import ChampionshipStatus
        
        championship = self.get_object()
        
        # Check if championship is finished
        if championship.status == ChampionshipStatus.FINISHED:
            return Response(
                {'detail': 'Não é possível adicionar participantes a um campeonato encerrado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # TODO: Implement participant creation logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)
    
    @action(detail=True, methods=['post'])
    def draw_groups(self, request, pk=None):
        """
        RF-PART-005: Automatic Group Draw Trigger
        POST /api/v1/championships/{id}/draw-groups
        """
        from championships.models import ChampionshipStatus
        
        championship = self.get_object()
        
        # Check if championship is finished
        if championship.status == ChampionshipStatus.FINISHED:
            return Response(
                {'detail': 'Não é possível sortear grupos de um campeonato encerrado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # TODO: Implement group draw logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)
    
    @action(detail=True, methods=['get'])
    def groups(self, request, pk=None):
        """
        RF-PART-007: Display Groups
        GET /api/v1/championships/{id}/groups
        """
        # TODO: Implement groups display logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)
    
    @action(detail=True, methods=['get'], url_path='group-standings/(?P<group_name>[^/.]+)')
    def group_standings(self, request, pk=None, group_name=None):
        """
        RF-GAME-004: Dynamic Group Standings Display
        GET /api/v1/championships/{id}/group-standings/{group_name}
        """
        # TODO: Implement group standings display logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)
    
    @action(detail=True, methods=['post'])
    def generate_knockout(self, request, pk=None):
        """
        RF-GAME-005: Knockout Bracket Generation
        POST /api/v1/championships/{id}/generate-knockout
        """
        from championships.models import ChampionshipStatus
        
        championship = self.get_object()
        
        # Check if championship is finished
        if championship.status == ChampionshipStatus.FINISHED:
            return Response(
                {'detail': 'Não é possível gerar chave de mata-mata de um campeonato encerrado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # TODO: Implement knockout bracket generation logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)
    
    @action(detail=True, methods=['post'])
    def finish(self, request, pk=None):
        """
        Finish championship by setting status to FINISHED.
        POST /api/v1/championships/{id}/finish/
        """
        from championships.models import ChampionshipStatus
        
        championship = self.get_object()
        
        # Check if championship is already finished
        if championship.status == ChampionshipStatus.FINISHED:
            return Response(
                {'detail': 'Campeonato já está encerrado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update status to FINISHED
        championship.status = ChampionshipStatus.FINISHED
        championship.save()
        
        serializer = self.get_serializer(championship)
        return Response(serializer.data, status=status.HTTP_200_OK)

