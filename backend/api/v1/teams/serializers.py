"""
Team serializers
"""
from rest_framework import serializers

from championships.models import TeamFC25, Country


class TeamFC25Serializer(serializers.ModelSerializer):
    """
    Serializer for TeamFC25 model.
    """
    country_name = serializers.CharField(source='country.name', read_only=True)
    country_code = serializers.CharField(source='country.country_code', read_only=True)
    country_flag = serializers.ImageField(source='country.flag', read_only=True)
    
    class Meta:
        model = TeamFC25
        fields = ['id', 'name', 'country', 'country_name', 'country_code', 'country_flag', 'type', 'crest']
        read_only_fields = ['id', 'country_name', 'country_code', 'country_flag']

