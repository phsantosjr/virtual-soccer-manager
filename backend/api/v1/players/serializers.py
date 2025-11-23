"""
Player serializers
"""
from rest_framework import serializers

from participants.models import Player


class PlayerSerializer(serializers.ModelSerializer):
    """
    Serializer for Player model.
    """
    class Meta:
        model = Player
        fields = ['id', 'user', 'team_name', 'rank_level', 'avatar_url', 'invite_sent', 'created_at']


class PlayerCreateSerializer(serializers.Serializer):
    """
    Serializer for creating a player (RF-AUTH-005).
    POST /api/v1/jogadores
    """
    nome_time = serializers.CharField(max_length=255)
    rank = serializers.IntegerField(min_value=1, max_value=5)
    email = serializers.EmailField(required=False, allow_blank=True)
    enviar_convite = serializers.BooleanField(default=False)

