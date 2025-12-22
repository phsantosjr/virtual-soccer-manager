"""
Game serializers
"""
from rest_framework import serializers

from games.models import Match, GroupStanding


class MatchSerializer(serializers.ModelSerializer):
    """
    Serializer for Match model.
    """
    home_participant = serializers.SerializerMethodField()
    away_participant = serializers.SerializerMethodField()
    home_participant_name = serializers.SerializerMethodField()
    away_participant_name = serializers.SerializerMethodField()
    home_team_name = serializers.SerializerMethodField()
    away_team_name = serializers.SerializerMethodField()
    home_team_crest = serializers.SerializerMethodField()
    away_team_crest = serializers.SerializerMethodField()
    round = serializers.CharField(source='round_number')
    match_number = serializers.IntegerField(source='round_number')
    score_home = serializers.IntegerField(allow_null=True, read_only=True)
    score_away = serializers.IntegerField(allow_null=True, read_only=True)
    penalty_score_home = serializers.IntegerField(allow_null=True, read_only=True)
    penalty_score_away = serializers.IntegerField(allow_null=True, read_only=True)
    is_walkover = serializers.BooleanField(read_only=True)
    walkover_winner = serializers.SerializerMethodField()
    scheduled_at = serializers.DateTimeField(source='scheduled_time', allow_null=True)
    finished_at = serializers.DateTimeField(source='reported_at', allow_null=True, read_only=True)
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = Match
        fields = ['id', 'championship', 'home_participant', 'away_participant', 
                  'home_participant_name', 'away_participant_name',
                  'home_team_name', 'away_team_name',
                  'home_team_crest', 'away_team_crest',
                  'round', 'match_number', 'score_home', 'score_away', 
                  'penalty_score_home', 'penalty_score_away', 'is_walkover',
                  'walkover_winner', 'status', 'scheduled_at', 'finished_at', 'stage', 'group_name']
    
    def get_home_participant(self, obj):
        """Return the ID of the home participant (SelectedTeam)."""
        if obj.player_home:
            # Get the SelectedTeam for this player and championship
            from participants.models import SelectedTeam
            try:
                selected_team = SelectedTeam.objects.select_related('team').get(
                    championship=obj.championship,
                    player=obj.player_home
                )
                return str(selected_team.id)
            except SelectedTeam.DoesNotExist:
                return None
        return None
    
    def get_away_participant(self, obj):
        """Return the ID of the away participant (SelectedTeam)."""
        if obj.player_away:
            # Get the SelectedTeam for this player and championship
            from participants.models import SelectedTeam
            try:
                selected_team = SelectedTeam.objects.select_related('team').get(
                    championship=obj.championship,
                    player=obj.player_away
                )
                return str(selected_team.id)
            except SelectedTeam.DoesNotExist:
                return None
        return None
    
    def _get_participant_info(self, player, championship):
        """Helper method to get participant information."""
        from participants.models import SelectedTeam
        if not player:
            return {
                'participant_name': '-',
                'team_name': '-',
                'team_crest': None
            }
        
        participant_name = player.team_name or '-'
        
        try:
            # Try to get from prefetched data if available
            selected_team = None
            if hasattr(player, '_selected_team_cache'):
                cached_teams = player._selected_team_cache
                # Prefetch with to_attr returns a list
                if isinstance(cached_teams, list) and len(cached_teams) > 0:
                    selected_team = cached_teams[0]
                elif cached_teams and not isinstance(cached_teams, list):
                    selected_team = cached_teams
            
            if not selected_team:
                selected_team = SelectedTeam.objects.select_related('team', 'team__country').filter(
                    championship=championship,
                    player=player
                ).first()
            
            if selected_team and selected_team.team:
                team_name = selected_team.team.name
                # Get team crest URL
                team_crest = None
                if selected_team.team.crest:
                    request = self.context.get('request')
                    if request:
                        team_crest = request.build_absolute_uri(selected_team.team.crest.url)
                    else:
                        team_crest = selected_team.team.crest.url
            else:
                team_name = participant_name
                team_crest = None
            
            return {
                'participant_name': participant_name,
                'team_name': team_name,
                'team_crest': team_crest
            }
        except Exception:
            return {
                'participant_name': participant_name,
                'team_name': participant_name,
                'team_crest': None
            }
    
    def get_home_participant_name(self, obj):
        """Return the name of the home participant."""
        info = self._get_participant_info(obj.player_home, obj.championship)
        return info['participant_name']
    
    def get_away_participant_name(self, obj):
        """Return the name of the away participant."""
        info = self._get_participant_info(obj.player_away, obj.championship)
        return info['participant_name']
    
    def get_home_team_name(self, obj):
        """Return the team name of the home participant."""
        info = self._get_participant_info(obj.player_home, obj.championship)
        return info['team_name']
    
    def get_away_team_name(self, obj):
        """Return the team name of the away participant."""
        info = self._get_participant_info(obj.player_away, obj.championship)
        return info['team_name']
    
    def get_home_team_crest(self, obj):
        """Return the team crest URL of the home participant."""
        info = self._get_participant_info(obj.player_home, obj.championship)
        return info['team_crest']
    
    def get_away_team_crest(self, obj):
        """Return the team crest URL of the away participant."""
        info = self._get_participant_info(obj.player_away, obj.championship)
        return info['team_crest']
    
    def get_walkover_winner(self, obj):
        """Get walkover winner if exists."""
        # TODO: Implement walkover winner logic if needed
        return None
    
    def get_status(self, obj):
        """Map Match status to frontend expected format."""
        # Map COMPLETED to FINISHED for frontend compatibility
        if obj.status == 'COMPLETED':
            return 'FINISHED'
        # Map SCHEDULED to SCHEDULED (same)
        elif obj.status == 'SCHEDULED':
            return 'SCHEDULED'
        # Map CANCELED to FINISHED or keep as is
        elif obj.status == 'CANCELED':
            return 'FINISHED'
        return obj.status


class MatchResultCreateSerializer(serializers.Serializer):
    """
    Serializer for creating/updating a match result.
    RF-GAME-002: Match Result Entry
    RF-GAME-007: Result Editing and Recalculation
    """
    score_home = serializers.IntegerField(min_value=0)
    score_away = serializers.IntegerField(min_value=0)
    penalty_score_home = serializers.IntegerField(min_value=0, required=False, allow_null=True)
    penalty_score_away = serializers.IntegerField(min_value=0, required=False, allow_null=True)
    is_walkover = serializers.BooleanField(default=False)


class GroupStandingSerializer(serializers.ModelSerializer):
    """
    Serializer for Group Standing model.
    RF-GAME-004: Dynamic Group Standings Display
    """
    player_team_name = serializers.CharField(source='player.team_name', read_only=True)
    
    class Meta:
        model = GroupStanding
        fields = ['id', 'championship', 'group_name', 'player', 'player_team_name', 'played', 'wins', 
                  'draws', 'losses', 'goals_for', 'goals_against', 'goal_difference', 'points', 'updated_at']

