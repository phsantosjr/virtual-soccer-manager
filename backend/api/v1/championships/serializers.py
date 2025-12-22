"""
Championship serializers
"""
from rest_framework import serializers

from championships.models import Championship, ChampionshipType, ChampionshipModerator, ChampionshipStatus, TeamFC25
from participants.models import SelectedTeam, ChampionshipGroup


class ChampionshipSerializer(serializers.ModelSerializer):
    """
    Serializer for Championship model.
    """
    type_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = Championship
        fields = ['id', 'title', 'admin', 'type', 'type_id', 'format', 'max_participants', 'group_rules', 'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'admin', 'type', 'format', 'created_at', 'updated_at']
        extra_kwargs = {
            'title': {'required': False},
        }
    
    def validate_max_participants(self, value):
        """
        Validate that max_participants is not less than or equal to current participants count.
        Only allow updates when championship is in DRAFT or REGISTRATION status.
        """
        if self.instance:
            # Check if championship is in DRAFT or REGISTRATION status
            if self.instance.status not in [ChampionshipStatus.DRAFT, ChampionshipStatus.REGISTRATION]:
                raise serializers.ValidationError(
                    'A quantidade máxima de participantes só pode ser alterada quando o campeonato está em modo DRAFT ou REGISTRATION.'
                )
            
            current_count = SelectedTeam.objects.filter(championship=self.instance).count()
            if value <= current_count:
                raise serializers.ValidationError(
                    f'A quantidade máxima de participantes ({value}) não pode ser menor ou igual ao número de participantes já convidados ({current_count}).'
                )
        return value
    
    def to_representation(self, instance):
        """
        Custom representation to ensure ForeignKey fields are serialized as IDs.
        RF-UI-001: Add contextual permission fields (is_owner, is_moderator).
        """
        representation = super().to_representation(instance)
        # Ensure admin is serialized as ID
        if 'admin' in representation and hasattr(instance, 'admin') and instance.admin:
            representation['admin'] = instance.admin.id
        
        # Ensure type is serialized as ID
        if 'type' in representation and hasattr(instance, 'type') and instance.type:
            representation['type'] = instance.type.id
        
        # RF-UI-001: Add contextual permission information
        request = self.context.get('request')
        if request and request.user and request.user.is_authenticated:
            # Check if user is owner (admin) of this championship
            representation['is_owner'] = instance.admin == request.user
            
            # Check if user is moderator of this championship
            representation['is_moderator'] = ChampionshipModerator.objects.filter(
                championship=instance,
                moderator=request.user,
                is_active=True
            ).exists()
        else:
            representation['is_owner'] = False
            representation['is_moderator'] = False
        
        return representation
    
    def create(self, validated_data):
        """
        Create a new championship.
        Automatically sets admin to the current user and format from the selected type.
        """
        # type_id is required for creation
        type_id = validated_data.pop('type_id', None)
        if not type_id:
            raise serializers.ValidationError({'type_id': 'Este campo é obrigatório na criação.'})
        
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
    
    def update(self, instance, validated_data):
        """
        Update a championship.
        Handle type_id if provided, but it's optional in updates.
        """
        # Remove type_id from validated_data if present (not used in updates)
        validated_data.pop('type_id', None)
        
        return super().update(instance, validated_data)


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
    country_id = serializers.IntegerField(source='country.id', read_only=True)
    country_name = serializers.CharField(source='country.name', read_only=True)
    
    class Meta:
        model = ChampionshipType
        fields = ['id', 'name', 'format_type', 'eligibility', 'country', 'country_id', 'country_name', 'continent']
        extra_kwargs = {
            'country': {'write_only': True, 'required': False, 'allow_null': True},
            'continent': {'required': False, 'allow_null': True},
        }


class AvailableTeamSerializer(serializers.ModelSerializer):
    """
    Serializer for available teams response.
    """
    crest_url = serializers.SerializerMethodField()
    country_flag_url = serializers.SerializerMethodField()
    country_name = serializers.CharField(source='country.name', read_only=True)
    
    class Meta:
        model = TeamFC25
        fields = ['id', 'name', 'crest_url', 'country_flag_url', 'country_name']
    
    def get_crest_url(self, obj):
        """Get the URL of the team crest."""
        if obj.crest and hasattr(obj.crest, 'url'):
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.crest.url)
            return obj.crest.url
        return None
    
    def get_country_flag_url(self, obj):
        """Get the URL of the country flag."""
        if obj.country.flag and hasattr(obj.country.flag, 'url'):
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.country.flag.url)
            return obj.country.flag.url
        return None


class ChampionshipParticipantSerializer(serializers.ModelSerializer):
    """
    Serializer for Championship Participants (SelectedTeam).
    Returns participants of a championship with their group assignment if available.
    """
    championship = serializers.UUIDField(source='championship.id', read_only=True)
    player = serializers.IntegerField(source='player.id', read_only=True)
    team = serializers.IntegerField(source='team.id', read_only=True)
    rank_level = serializers.IntegerField(source='player.rank_level', read_only=True)
    team_name = serializers.CharField(source='player.team_name', read_only=True)
    first_name = serializers.SerializerMethodField()
    team_selected_name = serializers.CharField(source='team.name', read_only=True)
    group_name = serializers.SerializerMethodField()
    user_id = serializers.SerializerMethodField()
    
    class Meta:
        model = SelectedTeam
        fields = ['id', 'championship', 'player', 'team', 'rank_level', 'team_name', 'first_name', 'team_selected_name', 'group_name', 'user_id', 'created_at']
    
    def get_first_name(self, obj):
        """Get the first name from the user if available."""
        if obj.player.user:
            return obj.player.user.first_name or ''
        return ''
    
    def get_group_name(self, obj):
        """Get the group name if the participant is assigned to a group."""
        group = ChampionshipGroup.objects.filter(
            championship=obj.championship,
            player=obj.player
        ).first()
        return group.group_name if group else None
    
    def get_user_id(self, obj):
        """Get the user ID if the player has an associated user."""
        if obj.player and obj.player.user:
            return obj.player.user.id
        return None

