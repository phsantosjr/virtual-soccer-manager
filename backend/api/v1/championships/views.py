"""
Championship views (RF-CAMP)
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Prefetch
from django.shortcuts import get_object_or_404

from championships.models import Championship, ChampionshipModerator, ChampionshipType
from participants.models import SelectedTeam, Player
from core.models import UserRole
from .serializers import ChampionshipSerializer, ChampionshipTypeSerializer, ChampionshipParticipantSerializer
from core.permissions import IsAdminOrModerator, IsChampionshipOwnerOrModerator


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
        
        RF-UI-001: Any authenticated user can create a championship (becomes OWNER).
        For update, delete, finish operations, requires OWNER (admin) or MODERATOR.
        For read operations (list, retrieve), requires authentication only.
        """
        if self.action == 'create':
            # RF-UI-001: Any authenticated user can create championships
            permission_classes = [IsAuthenticated]
        elif self.action in ['update', 'partial_update', 'destroy', 'finish', 'draw_groups', 'generate_knockout', 'moderators']:
            # Only OWNER (admin) or MODERATOR can modify/delete/finish/manage
            # This permission checks if user is owner of the championship OR has system role
            permission_classes = [IsChampionshipOwnerOrModerator]
        elif self.action == 'participants':
            # GET participants: any authenticated user with access to championship (via get_queryset)
            # POST participants: only owner or moderator
            # We'll handle this in the action itself
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """
        Filter championships based on user access.
        Note: All statuses (DRAFT, REGISTRATION, IN_PROGRESS, FINISHED) are included.
        
        IMPORTANT: Any user who is the owner (admin) of a championship can access it,
        regardless of their system role (ADMIN, MODERATOR, or PLAYER).
        
        Users can see championships where they are:
        1. Owner (admin field) - ALWAYS, regardless of system role
        2. Moderator (ChampionshipModerator) - if they are active moderators
        3. Participant (SelectedTeam) - if they have selected teams
        """
        import logging
        logger = logging.getLogger(__name__)
        
        user = self.request.user
        
        if not user or not user.is_authenticated:
            return Championship.objects.none()
        
        # Base query: Always include championships where user is the owner (admin)
        # This ensures that any user who created a championship can access it
        queryset_filters = Q(admin=user)
        
        # Also include championships where user is a moderator
        moderated_championship_ids = ChampionshipModerator.objects.filter(
            moderator=user,
            is_active=True
        ).values_list('championship_id', flat=True)
        
        if moderated_championship_ids:
            queryset_filters |= Q(id__in=moderated_championship_ids)
        
        # Also include championships where user is a participant
        player_ids = Player.objects.filter(user=user).values_list('id', flat=True)
        participant_championship_ids = []
        if player_ids:
            participant_championship_ids = list(SelectedTeam.objects.filter(
                player_id__in=player_ids
            ).values_list('championship_id', flat=True).distinct())
            
            if participant_championship_ids:
                queryset_filters |= Q(id__in=participant_championship_ids)
        
        # If user has ADMIN role, also include championships without admin (legacy data)
        if user.role == UserRole.ADMIN:
            queryset_filters |= Q(admin__isnull=True)
        
        queryset = Championship.objects.filter(queryset_filters).order_by('-created_at')
        
        # Debug logging
        total_count = queryset.count()
        owned_count = queryset.filter(admin=user).count()
        moderated_championship_ids_list = list(moderated_championship_ids) if moderated_championship_ids else []
        moderated_count = queryset.filter(id__in=moderated_championship_ids_list).count() if moderated_championship_ids_list else 0
        participant_count = queryset.filter(id__in=participant_championship_ids).count() if participant_championship_ids else 0
        
        logger.info(
            f'User {user.id} ({user.email}, role={user.role}): '
            f'Total: {total_count}, Owned: {owned_count}, '
            f'Moderated: {moderated_count}, Participant: {participant_count}'
        )
        
        return queryset
    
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
    
    @action(detail=True, methods=['get'], url_path='available-teams')
    def available_teams(self, request, pk=None):
        """
        RF-CAMP-007: Filter Available Teams by Eligibility Rule
        GET /api/v1/championships/{championship_id}/available-teams
        
        Returns teams available for selection based on championship type eligibility:
        - COUNTRY: returns teams from the specified country
        - CONTINENT: returns teams from countries in the specified continent
        - GLOBAL_ALL: returns all teams
        - WORLD_CUP: returns all national teams
        """
        import logging
        logger = logging.getLogger(__name__)
        
        from championships.models import TeamFC25, EligibilityType
        
        championship = self.get_object()
        championship_type = championship.type
        
        logger.info(f'Available teams request for championship {championship.id}, type: {championship_type.name}, eligibility: {championship_type.eligibility}')
        
        # Start with all teams
        queryset = TeamFC25.objects.select_related('country').all()
        
        # Filter based on eligibility type
        if championship_type.eligibility == EligibilityType.COUNTRY:
            # Filter by specific country
            if championship_type.country:
                logger.info(f'Filtering by country: {championship_type.country.name} (id: {championship_type.country.id})')
                queryset = queryset.filter(country=championship_type.country)
                # Debug: log teams found
                teams_count = queryset.count()
                logger.info(f'Found {teams_count} teams for country {championship_type.country.name}')
            else:
                logger.warning(f'Championship type {championship_type.name} has COUNTRY eligibility but no country set!')
        elif championship_type.eligibility == EligibilityType.CONTINENT:
            # Filter by continent (through country)
            if championship_type.continent:
                logger.info(f'Filtering by continent: {championship_type.continent}')
                queryset = queryset.filter(country__continent=championship_type.continent)
        elif championship_type.eligibility == EligibilityType.WORLD_CUP:
            # Only national teams
            queryset = queryset.filter(type='NATIONAL_TEAM')
        # GLOBAL_ALL: no filtering needed, return all teams
        
        # Allow teams to be selected multiple times (video game championship)
        # No need to exclude already selected teams
        
        # Debug: log final count
        final_count = queryset.count()
        logger.info(f'Returning {final_count} available teams')
        
        # Serialize and return
        from .serializers import AvailableTeamSerializer
        try:
            serializer = AvailableTeamSerializer(queryset, many=True, context={'request': request})
            data = serializer.data
            logger.info(f'Serialized {len(data)} teams successfully')
            return Response(data)
        except Exception as e:
            logger.error(f'Error serializing teams: {str(e)}', exc_info=True)
            return Response(
                {'detail': f'Erro ao serializar times: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get', 'post'])
    def participants(self, request, pk=None):
        """
        RF-PART-001: Add Participant and Assign Rank
        GET /api/v1/championships/{id}/participants - List participants
        POST /api/v1/championships/{id}/participants - Add participant
        """
        from championships.models import ChampionshipStatus
        import logging
        logger = logging.getLogger(__name__)
        
        # Try to get the championship
        try:
            championship = self.get_object()
        except Exception as e:
            # Log the error for debugging
            logger.warning(f'Error getting championship {pk}: {str(e)}')
            # Check if championship exists at all
            try:
                championship_exists = Championship.objects.filter(id=pk).exists()
                if championship_exists:
                    return Response(
                        {'detail': 'Campeonato não encontrado ou você não tem permissão para acessá-lo.'},
                        status=status.HTTP_404_NOT_FOUND
                    )
                else:
                    return Response(
                        {'detail': 'Campeonato não encontrado.'},
                        status=status.HTTP_404_NOT_FOUND
                    )
            except Exception:
                return Response(
                    {'detail': 'Erro ao verificar campeonato.'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        if request.method == 'GET':
            # List participants of the championship
            participants = SelectedTeam.objects.filter(championship=championship).select_related('player', 'player__user', 'team')
            serializer = ChampionshipParticipantSerializer(participants, many=True)
            return Response(serializer.data)
        
        elif request.method == 'POST':
            # Check if user is owner or moderator of the championship
            from championships.models import ChampionshipModerator
            is_owner = championship.admin == request.user
            is_moderator = ChampionshipModerator.objects.filter(
                championship=championship,
                moderator=request.user,
                is_active=True
            ).exists()
            has_system_role = request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]
            
            if not (is_owner or is_moderator or has_system_role):
                return Response(
                    {'detail': 'Você não tem permissão para adicionar participantes a este campeonato.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Check if championship is finished or in progress
            if championship.status == ChampionshipStatus.FINISHED:
                return Response(
                    {'detail': 'Não é possível adicionar participantes a um campeonato encerrado.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if championship.status == ChampionshipStatus.IN_PROGRESS:
                return Response(
                    {'detail': 'Não é possível adicionar participantes a um campeonato em andamento.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validate request data
            from api.v1.participants.serializers import ParticipantCreateSerializer
            serializer = ParticipantCreateSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
            # Check participant cap
            current_count = SelectedTeam.objects.filter(championship=championship).count()
            if current_count >= championship.max_participants:
                return Response(
                    {'detail': f'O campeonato já atingiu o limite de {championship.max_participants} participantes.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get validated data
            team_name = serializer.validated_data['team_name']
            rank_level = serializer.validated_data['rank_level']
            team_id = serializer.validated_data['team_id']
            email = serializer.validated_data.get('email', '').strip()
            first_name = serializer.validated_data.get('first_name', '').strip()
            last_name = serializer.validated_data.get('last_name', '').strip()
            
            # Validate team_id exists and is available
            from championships.models import TeamFC25
            try:
                team = TeamFC25.objects.get(id=team_id)
            except TeamFC25.DoesNotExist:
                return Response(
                    {'detail': 'Time não encontrado.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Allow teams to be selected multiple times (video game championship)
            
            # Get or create user if email is provided
            user = None
            if email:
                from django.contrib.auth import get_user_model
                User = get_user_model()
                
                # Check if user exists with this email
                try:
                    user = User.objects.get(email=email)
                    logger.info(f'User found with email {email}: id={user.id}, username={user.username}')
                except User.DoesNotExist:
                    # Create new user
                    # Generate username from email
                    username_base = email.split('@')[0]
                    username = username_base
                    counter = 1
                    while User.objects.filter(username=username).exists():
                        username = f"{username_base}{counter}"
                        counter += 1
                    
                    # Create user
                    user = User.objects.create_user(
                        username=username,
                        email=email,
                        first_name=first_name or '',
                        last_name=last_name or '',
                        role=UserRole.PLAYER,
                        is_active=True
                    )
                    logger.info(f'New user created with email {email}: id={user.id}, username={user.username}')
            
            # Create Player
            player = Player.objects.create(
                team_name=team_name,
                rank_level=rank_level,
                user=user  # Link to user if email was provided
            )
            
            # Create SelectedTeam
            selected_team = SelectedTeam.objects.create(
                championship=championship,
                player=player,
                team=team
            )
            
            # Return created participant
            participant_serializer = ChampionshipParticipantSerializer(selected_team)
            return Response(participant_serializer.data, status=status.HTTP_201_CREATED)
    
    
    @action(detail=True, methods=['post'], url_path='draw-groups')
    def draw_groups(self, request, pk=None):
        """
        RF-PART-005: Automatic Group Draw Trigger
        POST /api/v1/championships/{id}/draw-groups
        """
        import logging
        from championships.models import ChampionshipStatus
        from participants.tasks import draw_groups
        
        logger = logging.getLogger(__name__)
        
        # Log request details for debugging
        user = request.user
        logger.info(
            f'draw_groups called: user_id={user.id if user.is_authenticated else None}, '
            f'user_email={user.email if user.is_authenticated else None}, '
            f'championship_id={pk}'
        )
        
        # Get championship directly (bypass queryset filter for permission check)
        try:
            championship = Championship.objects.get(id=pk)
        except Championship.DoesNotExist:
            return Response(
                {'detail': 'Campeonato não encontrado.'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f'Error getting championship {pk}: {str(e)}')
            return Response(
                {'detail': 'Erro ao verificar campeonato.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Check permissions: user must be owner, moderator, or have ADMIN/MODERATOR role
        is_owner = championship.admin == user
        is_moderator = ChampionshipModerator.objects.filter(
            championship=championship,
            moderator=user,
            is_active=True
        ).exists()
        has_system_role = user.role in [UserRole.ADMIN, UserRole.MODERATOR]
        
        if not (is_owner or is_moderator or has_system_role):
            logger.warning(
                f'User {user.id} does not have permission to draw groups for championship {pk}. '
                f'is_owner={is_owner}, is_moderator={is_moderator}, has_system_role={has_system_role}'
            )
            return Response(
                {'detail': 'Você não tem permissão para realizar esta ação.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if championship is finished
        if championship.status == ChampionshipStatus.FINISHED:
            return Response(
                {'detail': 'Não é possível sortear grupos de um campeonato encerrado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if championship is in progress (already has groups)
        if championship.status == ChampionshipStatus.IN_PROGRESS:
            return Response(
                {'detail': 'Os grupos já foram sorteados para este campeonato.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate status: must be DRAFT or REGISTRATION
        if championship.status not in [ChampionshipStatus.DRAFT, ChampionshipStatus.REGISTRATION]:
            return Response(
                {'detail': f'O campeonato deve estar em DRAFT ou REGISTRATION para sortear grupos. Status atual: {championship.status}.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # If in DRAFT, automatically transition to REGISTRATION before drawing groups
        if championship.status == ChampionshipStatus.DRAFT:
            championship.status = ChampionshipStatus.REGISTRATION
            championship.save()
            logger.info(f'Championship {pk} status changed from DRAFT to REGISTRATION')
        
        # Trigger the Celery task asynchronously
        try:
            draw_groups.delay(str(championship.id))
            logger.info(f'Draw groups task started for championship {pk}')
            return Response(
                {'detail': 'Sorteio de grupos iniciado. Os grupos serão criados em breve.'},
                status=status.HTTP_202_ACCEPTED
            )
        except Exception as e:
            logger.error(f'Error starting draw_groups task for championship {pk}: {str(e)}')
            return Response(
                {'detail': f'Erro ao iniciar sorteio de grupos: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'], url_path='matches')
    def matches(self, request, pk=None):
        """
        GET /api/v1/championships/{id}/matches
        Returns all matches for the championship.
        """
        from games.models import Match
        from api.v1.games.serializers import MatchSerializer
        
        # Get championship directly (bypass queryset filter for permission check)
        try:
            championship = Championship.objects.get(id=pk)
        except Championship.DoesNotExist:
            return Response(
                {'detail': 'Campeonato não encontrado.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get all matches for this championship
        from participants.models import SelectedTeam
        
        matches = Match.objects.filter(
            championship=championship
        ).select_related(
            'player_home', 'player_away', 'championship',
            'player_home__user', 'player_away__user'
        ).prefetch_related(
            Prefetch(
                'player_home__selected_teams',
                queryset=SelectedTeam.objects.select_related('team', 'team__country').filter(championship=championship),
                to_attr='_selected_team_cache'
            ),
            Prefetch(
                'player_away__selected_teams',
                queryset=SelectedTeam.objects.select_related('team', 'team__country').filter(championship=championship),
                to_attr='_selected_team_cache'
            )
        ).order_by('stage', 'round_number', 'group_name')
        
        serializer = MatchSerializer(matches, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def groups(self, request, pk=None):
        """
        RF-PART-007: Display Groups
        GET /api/v1/championships/{id}/groups
        Returns a dictionary with group names as keys and lists of participants as values.
        """
        from participants.models import ChampionshipGroup
        
        championship = self.get_object()
        
        # Get all groups for this championship
        groups = ChampionshipGroup.objects.filter(
            championship=championship
        ).select_related('player').order_by('group_name', 'seed_level')
        
        # Organize groups by group_name
        groups_dict = {}
        for group in groups:
            if group.group_name not in groups_dict:
                groups_dict[group.group_name] = []
            
            groups_dict[group.group_name].append({
                'id': str(group.player.id),
                'team_name': group.player.team_name,
                'rank_level': group.player.rank_level,
                'seed_level': group.seed_level,
                'avatar_url': group.player.avatar_url,
            })
        
        return Response(groups_dict)
    
    @action(detail=True, methods=['get'], url_path='group-standings/(?P<group_name>[^/.]+)')
    def group_standings(self, request, pk=None, group_name=None):
        """
        RF-GAME-004: Dynamic Group Standings Display
        GET /api/v1/championships/{id}/group-standings/{group_name}
        Returns group standings for the specified group.
        """
        from games.models import GroupStanding
        from participants.models import SelectedTeam
        
        # Get championship directly (bypass queryset filter for permission check)
        try:
            championship = Championship.objects.get(id=pk)
        except Championship.DoesNotExist:
            return Response(
                {'detail': 'Campeonato não encontrado.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get group standings for this championship and group
        standings = GroupStanding.objects.filter(
            championship=championship,
            group_name=group_name
        ).select_related('player').order_by('-points', '-goal_difference', '-goals_for', '-wins')
        
        # If no standings exist yet, get players from ChampionshipGroup
        if not standings.exists():
            from participants.models import ChampionshipGroup
            groups = ChampionshipGroup.objects.filter(
                championship=championship,
                group_name=group_name
            ).select_related('player')
            
            # Create empty standings for each player in the group
            standings_data = []
            for group in groups:
                try:
                    selected_team = SelectedTeam.objects.select_related('team').get(
                        championship=championship,
                        player=group.player
                    )
                    participant_id = str(selected_team.id)
                    if selected_team.team and selected_team.team.crest:
                        team_crest_url = selected_team.team.crest.url
                    else:
                        team_crest_url = None
                    team_name = selected_team.team.name if selected_team.team else group.player.team_name or '-'
                except SelectedTeam.DoesNotExist:
                    participant_id = None
                    team_crest_url = None
                    team_name = group.player.team_name or '-'
                
                standings_data.append({
                    'participant_id': participant_id,
                    'player_name': group.player.team_name or '-',
                    'team_name': team_name,
                    'team_crest_url': team_crest_url,
                    'player_avatar_url': group.player.avatar_url,
                    'points': 0,
                    'goals_for': 0,
                    'goals_against': 0,
                    'goal_difference': 0,
                    'matches_played': 0,
                    'wins': 0,
                    'draws': 0,
                    'losses': 0,
                })
            
            return Response(standings_data)
        
        # Build response in the format expected by frontend
        standings_data = []
        for standing in standings:
            # Get the SelectedTeam (participant) for this player and championship
            try:
                selected_team = SelectedTeam.objects.select_related('team').get(
                    championship=championship,
                    player=standing.player
                )
                participant_id = str(selected_team.id)
                
                # Get team crest URL from the selected team
                if selected_team.team and selected_team.team.crest:
                    team_crest_url = selected_team.team.crest.url
                else:
                    team_crest_url = None
                team_name = selected_team.team.name if selected_team.team else standing.player.team_name or '-'
            except SelectedTeam.DoesNotExist:
                participant_id = None
                team_crest_url = None
                team_name = standing.player.team_name or '-'
            
            standings_data.append({
                'participant_id': participant_id,
                'player_name': standing.player.team_name or '-',
                'team_name': team_name,
                'team_crest_url': team_crest_url,
                'player_avatar_url': standing.player.avatar_url,
                'points': standing.points,
                'goals_for': standing.goals_for,
                'goals_against': standing.goals_against,
                'goal_difference': standing.goal_difference,
                'matches_played': standing.played,
                'wins': standing.wins,
                'draws': standing.draws,
                'losses': standing.losses,
            })
        
        return Response(standings_data)
    
    @action(detail=True, methods=['post'], url_path='generate-knockout')
    def generate_knockout(self, request, pk=None):
        """
        RF-GAME-005: Knockout Bracket Generation
        POST /api/v1/championships/{id}/generate-knockout
        """
        import logging
        from championships.models import ChampionshipStatus
        from games.models import Match, MatchStage, MatchStatus
        from games.tasks import calculate_group_standings
        
        logger = logging.getLogger(__name__)
        
        # Get championship directly (bypass queryset filter for permission check)
        try:
            championship = Championship.objects.get(id=pk)
        except Championship.DoesNotExist:
            return Response(
                {'detail': 'Campeonato não encontrado.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions: user must be owner, moderator, or have ADMIN/MODERATOR role
        is_owner = championship.admin == request.user
        is_moderator = ChampionshipModerator.objects.filter(
            championship=championship,
            moderator=request.user,
            is_active=True
        ).exists()
        has_system_role = request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]
        
        if not (is_owner or is_moderator or has_system_role):
            return Response(
                {'detail': 'Você não tem permissão para gerar a chave de mata-mata.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if championship is finished
        if championship.status == ChampionshipStatus.FINISHED:
            return Response(
                {'detail': 'Não é possível gerar chave de mata-mata de um campeonato encerrado.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if all group stage matches are completed
        group_matches = Match.objects.filter(
            championship=championship,
            stage=MatchStage.GROUP_STAGE
        )
        
        if not group_matches.exists():
            return Response(
                {'detail': 'Não há jogos da fase de grupos para este campeonato.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        incomplete_matches = group_matches.exclude(status=MatchStatus.COMPLETED)
        if incomplete_matches.exists():
            incomplete_count = incomplete_matches.count()
            total_count = group_matches.count()
            return Response(
                {'detail': f'Ainda há {incomplete_count} de {total_count} jogos da fase de grupos não finalizados. Finalize todos os jogos antes de gerar a chave de mata-mata.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Recalculate all group standings to ensure they're up to date
        # Do this BEFORE checking for existing knockout matches to ensure standings are fresh
        from participants.models import ChampionshipGroup
        from games.tasks import generate_knockout_bracket
        
        groups = ChampionshipGroup.objects.filter(championship=championship).values_list('group_name', flat=True).distinct()
        for group_name in groups:
            calculate_group_standings.delay(str(championship.id), group_name)
        
        # Check if knockout matches already exist AFTER recalculating standings
        # The generate_knockout_bracket function will handle deletion if needed
        existing_knockout = Match.objects.filter(
            championship=championship
        ).exclude(stage=MatchStage.GROUP_STAGE)
        
        if existing_knockout.exists():
            return Response(
                {'detail': 'A chave de mata-mata já foi gerada para este campeonato.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Generate knockout bracket
        try:
            result = generate_knockout_bracket(str(championship.id))
            logger.info(f'Knockout bracket generated for championship {championship.id}: {result}')
            
            return Response({
                'detail': 'Chave de mata-mata gerada com sucesso!',
                'qualified_teams': result['qualified_teams'],
                'bracket_size': result['bracket_size'],
                'stages': result['stages'],
                'matches_created': result['matches_created']
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(f'Error generating knockout bracket: {str(e)}', exc_info=True)
            return Response(
                {'detail': f'Erro ao gerar chave de mata-mata: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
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


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_participant(request, championship_id, participant_id):
    """
    DELETE /api/v1/championships/{championship_id}/participants/{participant_id}/
    Delete a participant from the championship.
    """
    from championships.models import ChampionshipStatus, ChampionshipModerator
    import logging
    logger = logging.getLogger(__name__)
    
    # Get the championship
    try:
        championship = Championship.objects.get(id=championship_id)
    except Championship.DoesNotExist:
        return Response(
            {'detail': 'Campeonato não encontrado.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check permissions
    is_owner = championship.admin == request.user
    is_moderator = ChampionshipModerator.objects.filter(
        championship=championship,
        moderator=request.user,
        is_active=True
    ).exists()
    has_system_role = request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]
    
    if not (is_owner or is_moderator or has_system_role):
        return Response(
            {'detail': 'Você não tem permissão para remover participantes deste campeonato.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Check if championship is finished or in progress
    if championship.status == ChampionshipStatus.FINISHED:
        return Response(
            {'detail': 'Não é possível remover participantes de um campeonato encerrado.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if championship.status == ChampionshipStatus.IN_PROGRESS:
        return Response(
            {'detail': 'Não é possível remover participantes de um campeonato em andamento.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Get the participant (SelectedTeam)
    try:
        participant = SelectedTeam.objects.get(
            id=participant_id,
            championship=championship
        )
    except SelectedTeam.DoesNotExist:
        return Response(
            {'detail': 'Participante não encontrado neste campeonato.'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Delete the participant
    participant.delete()
    
    return Response(
        {'detail': 'Participante removido com sucesso.'},
        status=status.HTTP_200_OK
    )

