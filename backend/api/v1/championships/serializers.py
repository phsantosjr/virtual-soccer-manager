"""
Championship serializers
"""
from rest_framework import serializers

from championships.models import Championship, ChampionshipType, ChampionshipModerator


class ChampionshipSerializer(serializers.ModelSerializer):
    """
    Serializer for Championship model.
    """
    class Meta:
        model = Championship
        fields = ['id', 'title', 'admin', 'type', 'format', 'max_participants', 'group_rules', 'status', 'created_at', 'updated_at']


class ChampionshipModeratorSerializer(serializers.ModelSerializer):
    """
    Serializer for Championship Moderator association.
    """
    class Meta:
        model = ChampionshipModerator
        fields = ['id', 'championship', 'moderator', 'is_active', 'created_at']


class AvailableTeamSerializer(serializers.Serializer):
    """
    Serializer for available teams response.
    """
    id = serializers.IntegerField()
    name = serializers.CharField()
    crest_url = serializers.URLField(allow_null=True)
    country_flag_url = serializers.URLField(allow_null=True)

