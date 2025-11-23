"""
Game models for Virtual Soccer Manager.
"""
from django.db import models
from django.conf import settings
from championships.models import Championship
from participants.models import Player


class MatchStage(models.TextChoices):
    GROUP_STAGE = 'GROUP_STAGE', 'Group Stage'
    ROUND_OF_16 = 'ROUND_OF_16', 'Round of 16'
    QUARTER_FINALS = 'QUARTER_FINALS', 'Quarter Finals'
    SEMI_FINALS = 'SEMI_FINALS', 'Semi Finals'
    FINAL = 'FINAL', 'Final'


class MatchStatus(models.TextChoices):
    SCHEDULED = 'SCHEDULED', 'Scheduled'
    COMPLETED = 'COMPLETED', 'Completed'
    CANCELED = 'CANCELED', 'Canceled'


class Match(models.Model):
    """Scheduled matches."""
    championship = models.ForeignKey(Championship, on_delete=models.CASCADE, related_name='matches')
    group_name = models.CharField(max_length=10, blank=True, null=True)  # NULL for knockout stages
    player_home = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='home_matches')
    player_away = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='away_matches')
    round_number = models.IntegerField()
    stage = models.CharField(max_length=20, choices=MatchStage.choices)
    status = models.CharField(max_length=20, choices=MatchStatus.choices, default=MatchStatus.SCHEDULED)
    scheduled_time = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['championship', 'stage', 'round_number', 'group_name']
        indexes = [
            models.Index(fields=['championship', 'stage', 'status']),
            models.Index(fields=['championship', 'group_name']),
        ]
    
    def __str__(self):
        return f'{self.championship.title} - {self.player_home.team_name} vs {self.player_away.team_name}'


class MatchResult(models.Model):
    """Match outcomes (1:1 relationship with Match)."""
    match = models.OneToOneField(Match, on_delete=models.CASCADE, primary_key=True, related_name='result')
    score_home = models.IntegerField()
    score_away = models.IntegerField()
    is_walkover = models.BooleanField(default=False)
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='reported_results')
    reported_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f'{self.match} - {self.score_home}x{self.score_away}'


class GroupStanding(models.Model):
    """Calculated group standings table."""
    championship = models.ForeignKey(Championship, on_delete=models.CASCADE, related_name='standings')
    group_name = models.CharField(max_length=10)
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='standings')
    played = models.IntegerField(default=0)
    wins = models.IntegerField(default=0)
    draws = models.IntegerField(default=0)
    losses = models.IntegerField(default=0)
    goals_for = models.IntegerField(default=0)
    goals_against = models.IntegerField(default=0)
    goal_difference = models.IntegerField(default=0)
    points = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = [['championship', 'group_name', 'player']]
        ordering = ['championship', 'group_name', '-points', '-goal_difference', '-goals_for', '-wins']
        indexes = [
            models.Index(fields=['championship', 'group_name', '-points', '-goal_difference']),
        ]
    
    def __str__(self):
        return f'{self.championship.title} - Group {self.group_name} - {self.player.team_name} ({self.points} pts)'

