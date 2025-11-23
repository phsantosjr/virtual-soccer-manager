"""
Participant models for Virtual Soccer Manager.
"""
from django.db import models
from django.conf import settings
from championships.models import Championship, TeamFC25


class Player(models.Model):
    """Participation profiles."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='player_profiles')
    team_name = models.CharField(max_length=255)
    rank_level = models.IntegerField()  # 1 (lowest) to 5 (highest)
    avatar_url = models.URLField(max_length=512, blank=True, null=True)
    invite_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-rank_level', 'team_name']
    
    def __str__(self):
        return self.team_name


class SelectedTeam(models.Model):
    """Player-Team Association."""
    championship = models.ForeignKey(Championship, on_delete=models.CASCADE, related_name='selected_teams')
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='selected_teams')
    team = models.ForeignKey(TeamFC25, on_delete=models.PROTECT, related_name='selections')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [['championship', 'team']]
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.championship.title} - {self.player.team_name} ({self.team.name})'


class ChampionshipGroup(models.Model):
    """Groups formed after draw."""
    championship = models.ForeignKey(Championship, on_delete=models.CASCADE, related_name='groups')
    group_name = models.CharField(max_length=10)
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='group_assignments')
    seed_level = models.IntegerField()  # rank_level at the time of draw
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [['championship', 'group_name', 'player']]
        ordering = ['championship', 'group_name', 'seed_level']
    
    def __str__(self):
        return f'{self.championship.title} - Group {self.group_name} - {self.player.team_name}'

