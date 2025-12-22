from django.contrib import admin
from .models import Match, GroupStanding


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ['championship', 'stage', 'group_name', 'player_home', 'player_away', 'status', 'round_number', 
                    'score_home', 'score_away', 'penalty_score_home', 'penalty_score_away', 'is_walkover', 'reported_at']
    list_filter = ['stage', 'status', 'championship', 'is_walkover']
    search_fields = ['championship__title', 'player_home__team_name', 'player_away__team_name']
    readonly_fields = ['created_at', 'updated_at', 'reported_at']
    fieldsets = (
        ('Match Information', {
            'fields': ('championship', 'stage', 'group_name', 'player_home', 'player_away', 'round_number', 'status', 'scheduled_time')
        }),
        ('Result', {
            'fields': ('score_home', 'score_away', 'penalty_score_home', 'penalty_score_away', 'is_walkover', 'reported_by', 'reported_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(GroupStanding)
class GroupStandingAdmin(admin.ModelAdmin):
    list_display = ['championship', 'group_name', 'player', 'points', 'played', 'wins', 'draws', 'losses', 'goal_difference']
    list_filter = ['championship', 'group_name']
    search_fields = ['championship__title', 'player__team_name']
    readonly_fields = ['updated_at']
    ordering = ['championship', 'group_name', '-points', '-goal_difference', '-goals_for']

