"""
Authentication serializers
"""
from rest_framework import serializers


class AccountLinkSerializer(serializers.Serializer):
    """
    Serializer for account linking (RF-AUTH-007).
    """
    email = serializers.EmailField()
    auth0_id = serializers.CharField()

