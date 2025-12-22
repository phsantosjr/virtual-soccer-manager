"""
Game views (RF-GAME)
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import transaction

from games.models import Match, GroupStanding, MatchStatus, MatchStage
from .serializers import MatchSerializer, MatchResultCreateSerializer, GroupStandingSerializer
from core.permissions import IsAdminOrModerator
from rest_framework import permissions
from core.models import UserRole


class IsMatchChampionshipOwnerOrModerator(permissions.BasePermission):
    """
    Permission check for match result submission.
    Allows access if user is owner or moderator of the championship that the match belongs to.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # For detail actions, get the match and check its championship
        if hasattr(view, 'kwargs') and view.kwargs.get('pk'):
            try:
                from championships.models import ChampionshipModerator
                match_id = view.kwargs.get('pk')
                match = Match.objects.select_related('championship').get(id=match_id)
                championship = match.championship
                
                # Check if user is owner (admin) of the championship
                is_owner = championship.admin == request.user
                
                # Check if user is moderator of the championship
                is_moderator = ChampionshipModerator.objects.filter(
                    championship=championship,
                    moderator=request.user,
                    is_active=True
                ).exists()
                
                # Also allow if user has ADMIN or MODERATOR system role
                has_system_role = request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]
                
                return is_owner or is_moderator or has_system_role
            except Match.DoesNotExist:
                return False
            except Exception:
                # Fallback to system role check
                return request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]
        
        # For list actions, fallback to system role check
        return request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]


class MatchViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Match operations (read-only for now).
    """
    queryset = Match.objects.all()
    serializer_class = MatchSerializer
    permission_classes = [IsAdminOrModerator]
    
    def get_permissions(self):
        """
        Override to use championship-specific permissions for submit_result action.
        """
        if self.action == 'submit_result':
            # For submitting results, check if user is owner or moderator of the championship
            return [IsMatchChampionshipOwnerOrModerator()]
        return super().get_permissions()
    
    @action(detail=True, methods=['post'], url_path='result')
    def submit_result(self, request, pk=None):
        """
        RF-GAME-002: Match Result Entry
        POST /api/v1/matches/{match_id}/result/
        
        Creates a match result and updates match status to COMPLETED.
        Also triggers group standings calculation if it's a group stage match.
        """
        # Get the match
        match = self.get_object()
        
        # Validate match status
        if match.status == MatchStatus.COMPLETED:
            return Response(
                {'detail': 'Este jogo já foi finalizado. Use PUT para editar o resultado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if match.status == MatchStatus.CANCELED:
            return Response(
                {'detail': 'Não é possível lançar placar para um jogo cancelado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate input data
        serializer = MatchResultCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        validated_data = serializer.validated_data
        
        with transaction.atomic():
            # Update match with result data
            match.score_home = validated_data['score_home']
            match.score_away = validated_data['score_away']
            match.penalty_score_home = validated_data.get('penalty_score_home')
            match.penalty_score_away = validated_data.get('penalty_score_away')
            match.is_walkover = validated_data.get('is_walkover', False)
            match.reported_by = request.user
            from django.utils import timezone
            match.reported_at = timezone.now()
            match.status = MatchStatus.COMPLETED
            match.save()
            
            # If it's a group stage match, calculate standings synchronously for immediate update
            if match.stage == MatchStage.GROUP_STAGE and match.group_name:
                # Calculate standings inline for immediate update
                from participants.models import ChampionshipGroup
                import logging
                logger = logging.getLogger(__name__)
                
                group = match.group_name
                championship = match.championship
                calculation_success = False
                
                try:
                    # Get all players in this group
                    players_in_group = ChampionshipGroup.objects.filter(
                        championship=championship,
                        group_name=group
                    ).values_list('player_id', flat=True)
                    
                    if not players_in_group.exists():
                        logger.warning(f'No players found in group {group} for championship {championship.id}')
                        raise ValueError(f'No players found in group {group}')
                    
                    # Reset standings for all players in this group
                    GroupStanding.objects.filter(
                        championship=championship,
                        group_name=group
                    ).delete()
                    
                    # Initialize standings for each player
                    for player_id in players_in_group:
                        GroupStanding.objects.create(
                            championship=championship,
                            group_name=group,
                            player_id=player_id,
                            played=0,
                            wins=0,
                            draws=0,
                            losses=0,
                            goals_for=0,
                            goals_against=0,
                            goal_difference=0,
                            points=0
                        )
                    
                    # Get all completed matches for this group
                    completed_matches = Match.objects.filter(
                        championship=championship,
                        group_name=group,
                        stage=MatchStage.GROUP_STAGE,
                        status=MatchStatus.COMPLETED
                    ).exclude(score_home__isnull=True).exclude(score_away__isnull=True)
                    
                    # Calculate standings
                    for completed_match in completed_matches:
                        if completed_match.score_home is None or completed_match.score_away is None:
                            continue
                        
                        try:
                            home_standing = GroupStanding.objects.get(
                                championship=championship,
                                group_name=group,
                                player=completed_match.player_home
                            )
                            away_standing = GroupStanding.objects.get(
                                championship=championship,
                                group_name=group,
                                player=completed_match.player_away
                            )
                        except GroupStanding.DoesNotExist as e:
                            logger.error(f'Standing not found for match {completed_match.id}: {str(e)}')
                            # Re-initialize missing standings
                            if not GroupStanding.objects.filter(
                                championship=championship,
                                group_name=group,
                                player=completed_match.player_home
                            ).exists():
                                GroupStanding.objects.create(
                                    championship=championship,
                                    group_name=group,
                                    player=completed_match.player_home,
                                    played=0, wins=0, draws=0, losses=0,
                                    goals_for=0, goals_against=0, goal_difference=0, points=0
                                )
                            if not GroupStanding.objects.filter(
                                championship=championship,
                                group_name=group,
                                player=completed_match.player_away
                            ).exists():
                                GroupStanding.objects.create(
                                    championship=championship,
                                    group_name=group,
                                    player=completed_match.player_away,
                                    played=0, wins=0, draws=0, losses=0,
                                    goals_for=0, goals_against=0, goal_difference=0, points=0
                                )
                            # Retry getting standings
                            home_standing = GroupStanding.objects.get(
                                championship=championship,
                                group_name=group,
                                player=completed_match.player_home
                            )
                            away_standing = GroupStanding.objects.get(
                                championship=championship,
                                group_name=group,
                                player=completed_match.player_away
                            )
                        
                        # Update home player stats
                        home_standing.played += 1
                        home_standing.goals_for += completed_match.score_home
                        home_standing.goals_against += completed_match.score_away
                        
                        # Update away player stats
                        away_standing.played += 1
                        away_standing.goals_for += completed_match.score_away
                        away_standing.goals_against += completed_match.score_home
                        
                        # Determine winner
                        if completed_match.score_home > completed_match.score_away:
                            home_standing.wins += 1
                            home_standing.points += 3
                            away_standing.losses += 1
                        elif completed_match.score_away > completed_match.score_home:
                            away_standing.wins += 1
                            away_standing.points += 3
                            home_standing.losses += 1
                        else:
                            home_standing.draws += 1
                            home_standing.points += 1
                            away_standing.draws += 1
                            away_standing.points += 1
                        
                        # Update goal difference
                        home_standing.goal_difference = home_standing.goals_for - home_standing.goals_against
                        away_standing.goal_difference = away_standing.goals_for - away_standing.goals_against
                        
                        home_standing.save()
                        away_standing.save()
                    
                    calculation_success = True
                    logger.info(f'Standings calculated successfully for group {group}')
                    
                except Exception as e:
                    # Log error but don't fail the request
                    logger.error(f'Error calculating standings synchronously: {str(e)}', exc_info=True)
                    calculation_success = False
                
                # Always ensure fallback to async task if sync calculation failed or as backup
                if not calculation_success:
                    try:
                        from games.tasks import calculate_group_standings
                        calculate_group_standings.delay(str(championship.id), group)
                        logger.info(f'Standings calculation queued as async task for group {group}')
                    except Exception as async_error:
                        logger.error(f'Error queuing async standings calculation: {str(async_error)}', exc_info=True)
        
        match_serializer = MatchSerializer(match, context={'request': request})
        return Response(match_serializer.data, status=status.HTTP_200_OK)


class GroupStandingViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Group Standings (read-only).
    
    RF-GAME-004: Dynamic Group Standings Display
    """
    queryset = GroupStanding.objects.all()
    serializer_class = GroupStandingSerializer

