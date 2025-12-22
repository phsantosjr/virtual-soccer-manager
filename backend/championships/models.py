"""
Championship models for Virtual Soccer Manager.
"""
import uuid
from django.db import models
from django.conf import settings


class Continent(models.TextChoices):
    ASIA = 'ASIA', 'Asia'
    EUROPE = 'EUROPE', 'Europe'
    SOUTH_AMERICA = 'SOUTH_AMERICA', 'South America'
    NORTH_AMERICA = 'NORTH_AMERICA', 'North America'
    AFRICA = 'AFRICA', 'Africa'
    OCEANIA = 'OCEANIA', 'Oceania'


class Country(models.Model):
    """Lookup table for countries."""
    country_code = models.CharField(max_length=3, unique=True, db_index=True)
    name = models.CharField(max_length=100, unique=True)
    continent = models.CharField(max_length=20, choices=Continent.choices)
    flag = models.ImageField(upload_to='flags/', blank=True, null=True)
    
    class Meta:
        verbose_name_plural = 'Countries'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class FormatType(models.TextChoices):
    KNOCKOUT = 'KNOCKOUT', 'Knockout'
    GROUPS_AND_KNOCKOUT = 'GROUPS_AND_KNOCKOUT', 'Groups and Knockout'


class EligibilityType(models.TextChoices):
    COUNTRY = 'COUNTRY', 'Country'
    CONTINENT = 'CONTINENT', 'Continent'
    GLOBAL_ALL = 'GLOBAL_ALL', 'Global All'
    WORLD_CUP = 'WORLD_CUP', 'World Cup'


class ChampionshipType(models.Model):
    """Lookup table for championship types."""
    name = models.CharField(max_length=100, unique=True)
    format_type = models.CharField(max_length=20, choices=FormatType.choices)
    eligibility = models.CharField(max_length=20, choices=EligibilityType.choices)
    country = models.ForeignKey(Country, on_delete=models.PROTECT, blank=True, null=True, related_name='championship_types')
    continent = models.CharField(max_length=20, choices=Continent.choices, blank=True, null=True)
    
    class Meta:
        ordering = ['name']
    
    def clean(self):
        """Validate eligibility rules."""
        from django.core.exceptions import ValidationError
        
        if self.eligibility == EligibilityType.COUNTRY:
            if not self.country:
                raise ValidationError({'country': 'Country must be specified when eligibility is COUNTRY.'})
            if self.continent:
                raise ValidationError({'continent': 'Continent should not be specified when eligibility is COUNTRY.'})
        elif self.eligibility == EligibilityType.CONTINENT:
            if not self.continent:
                raise ValidationError({'continent': 'Continent must be specified when eligibility is CONTINENT.'})
            if self.country:
                raise ValidationError({'country': 'Country should not be specified when eligibility is CONTINENT.'})
        elif self.eligibility == EligibilityType.GLOBAL_ALL:
            if self.country:
                raise ValidationError({'country': 'Country should not be specified when eligibility is GLOBAL_ALL.'})
            if self.continent:
                raise ValidationError({'continent': 'Continent should not be specified when eligibility is GLOBAL_ALL.'})
        elif self.eligibility == EligibilityType.WORLD_CUP:
            if self.country:
                raise ValidationError({'country': 'Country should not be specified when eligibility is WORLD_CUP.'})
            if self.continent:
                raise ValidationError({'continent': 'Continent should not be specified when eligibility is WORLD_CUP.'})
    
    def save(self, *args, **kwargs):
        """Override save to call clean validation."""
        self.full_clean()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class TeamType(models.TextChoices):
    CLUB = 'CLUB', 'Club'
    NATIONAL_TEAM = 'NATIONAL_TEAM', 'National Team'


class TeamFC25(models.Model):
    """Global catalog of teams."""
    name = models.CharField(max_length=255, unique=True)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='teams')
    type = models.CharField(max_length=20, choices=TeamType.choices)
    crest = models.ImageField(upload_to='crests/', blank=True, null=True)
    
    class Meta:
        verbose_name = 'Team FC25'
        verbose_name_plural = 'Teams FC25'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class ChampionshipStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft'
    REGISTRATION = 'REGISTRATION', 'Registration'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    FINISHED = 'FINISHED', 'Finished'


class Championship(models.Model):
    """Main championship object."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    admin = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='administered_championships')
    type = models.ForeignKey(ChampionshipType, on_delete=models.PROTECT, related_name='championships')
    format = models.CharField(max_length=20, choices=FormatType.choices)
    max_participants = models.IntegerField()
    group_rules = models.JSONField(blank=True, null=True)  # JSONB in PostgreSQL
    status = models.CharField(max_length=20, choices=ChampionshipStatus.choices, default=ChampionshipStatus.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class ChampionshipModerator(models.Model):
    """Association between championships and moderators."""
    championship = models.ForeignKey(Championship, on_delete=models.CASCADE, related_name='moderators')
    moderator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='moderated_championships')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [['championship', 'moderator']]
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.championship.title} - {self.moderator.username}'

