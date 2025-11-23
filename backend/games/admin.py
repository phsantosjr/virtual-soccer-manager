from django.contrib import admin
from .models import Match, MatchResult, GroupStanding


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ['championship', 'stage', 'group_name', 'player_home', 'player_away', 'status', 'round_number']
    list_filter = ['stage', 'status', 'championship']
    search_fields = ['championship__title', 'player_home__team_name', 'player_away__team_name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(MatchResult)
class MatchResultAdmin(admin.ModelAdmin):
    list_display = ['match', 'score_home', 'score_away', 'is_walkover', 'reported_by', 'reported_at']
    list_filter = ['is_walkover', 'reported_at']
    readonly_fields = ['reported_at']


@admin.register(GroupStanding)
class GroupStandingAdmin(admin.ModelAdmin):
    list_display = ['championship', 'group_name', 'player', 'points', 'played', 'wins', 'draws', 'losses', 'goal_difference']
    list_filter = ['championship', 'group_name']
    search_fields = ['championship__title', 'player__team_name']
    readonly_fields = ['updated_at']
    ordering = ['championship', 'group_name', '-points', '-goal_difference', '-goals_for']

