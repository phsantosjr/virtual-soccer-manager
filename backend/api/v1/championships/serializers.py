"""
Championship serializers
"""
from rest_framework import serializers

from championships.models import Championship, ChampionshipType, ChampionshipModerator, ChampionshipStatus


class ChampionshipSerializer(serializers.ModelSerializer):
    """
    Serializer for Championship model.
    """
    type_id = serializers.IntegerField(write_only=True, required=True)
    
    class Meta:
        model = Championship
        fields = ['id', 'title', 'admin', 'type', 'type_id', 'format', 'max_participants', 'group_rules', 'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'admin', 'type', 'format', 'created_at', 'updated_at']
    
    def to_representation(self, instance):
        """
        Custom representation to ensure ForeignKey fields are serialized as IDs.
        """
        representation = super().to_representation(instance)
        # Ensure admin is serialized as ID
        if 'admin' in representation and hasattr(instance, 'admin') and instance.admin:
            representation['admin'] = instance.admin.id
        # Ensure type is serialized as ID
        if 'type' in representation and hasattr(instance, 'type') and instance.type:
            representation['type'] = instance.type.id
        return representation
    
    def create(self, validated_data):
        """
        Create a new championship.
        Automatically sets admin to the current user and format from the selected type.
        """
        # Remove type_id from validated_data and get the type object
        type_id = validated_data.pop('type_id')
        championship_type = ChampionshipType.objects.get(id=type_id)
        
        # Set admin to the current user
        validated_data['admin'] = self.context['request'].user
        
        # Set type and format from the championship type
        validated_data['type'] = championship_type
        validated_data['format'] = championship_type.format_type
        
        # Set default status if not provided
        if 'status' not in validated_data:
            validated_data['status'] = ChampionshipStatus.DRAFT
        
        return super().create(validated_data)


class ChampionshipModeratorSerializer(serializers.ModelSerializer):
    """
    Serializer for Championship Moderator association.
    """
    class Meta:
        model = ChampionshipModerator
        fields = ['id', 'championship', 'moderator', 'is_active', 'created_at']


class ChampionshipTypeSerializer(serializers.ModelSerializer):
    """
    Serializer for ChampionshipType model.
    """
    class Meta:
        model = ChampionshipType
        fields = ['id', 'name', 'format_type', 'eligibility', 'eligibility_param']


class AvailableTeamSerializer(serializers.Serializer):
    """
    Serializer for available teams response.
    """
    id = serializers.IntegerField()
    name = serializers.CharField()
    crest = serializers.ImageField(allow_null=True)
    country_flag = serializers.ImageField(allow_null=True)

