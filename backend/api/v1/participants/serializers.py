"""
Participant serializers
"""
from rest_framework import serializers

from participants.models import Player, SelectedTeam, ChampionshipGroup


class ParticipantSerializer(serializers.ModelSerializer):
    """
    Serializer for Participant (Player) model.
    RF-PART-001: Add Participant and Assign Rank
    """
    class Meta:
        model = Player
        fields = ['id', 'user', 'team_name', 'rank_level', 'avatar_url', 'invite_sent', 'created_at']


class ParticipantCreateSerializer(serializers.Serializer):
    """
    Serializer for creating a participant.
    """
    team_name = serializers.CharField(max_length=255)
    rank_level = serializers.IntegerField(min_value=1, max_value=5)
    team_id = serializers.IntegerField()
    email = serializers.EmailField(required=False, allow_blank=True)
    first_name = serializers.CharField(required=False, allow_blank=True, max_length=150)
    last_name = serializers.CharField(required=False, allow_blank=True, max_length=150)
    enviar_convite = serializers.BooleanField(default=False)


class ChampionshipGroupSerializer(serializers.ModelSerializer):
    """
    Serializer for Championship Group.
    RF-PART-007: Display Groups
    """
    player_team_name = serializers.CharField(source='player.team_name', read_only=True)
    player_rank_level = serializers.IntegerField(source='player.rank_level', read_only=True)
    
    class Meta:
        model = ChampionshipGroup
        fields = ['id', 'championship', 'group_name', 'player', 'player_team_name', 'player_rank_level', 'seed_level', 'created_at']

