"""
Game serializers
"""
from rest_framework import serializers

from games.models import Match, MatchResult, GroupStanding


class MatchSerializer(serializers.ModelSerializer):
    """
    Serializer for Match model.
    """
    class Meta:
        model = Match
        fields = ['id', 'championship', 'group_name', 'player_home', 'player_away', 
                  'round_number', 'stage', 'status', 'scheduled_time', 'created_at', 'updated_at']


class MatchResultSerializer(serializers.ModelSerializer):
    """
    Serializer for Match Result model.
    RF-GAME-002: Match Result Entry
    RF-GAME-007: Result Editing and Recalculation
    """
    class Meta:
        model = MatchResult
        fields = ['match', 'score_home', 'score_away', 'is_walkover', 'reported_by', 'reported_at']


class MatchResultCreateSerializer(serializers.Serializer):
    """
    Serializer for creating a match result.
    """
    score_home = serializers.IntegerField(min_value=0)
    score_away = serializers.IntegerField(min_value=0)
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

