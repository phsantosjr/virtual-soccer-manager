"""
Profile serializers
"""
from rest_framework import serializers

from core.models import User


class ProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for User Profile.
    """
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'avatar_url', 'role', 'phone', 'created_at', 'date_joined']
        read_only_fields = ['id', 'username', 'email', 'role', 'created_at', 'date_joined']

