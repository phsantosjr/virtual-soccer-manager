from django.contrib import admin
from .models import Player, SelectedTeam, ChampionshipGroup


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ['team_name', 'user', 'rank_level', 'invite_sent', 'created_at']
    list_filter = ['rank_level', 'invite_sent']
    search_fields = ['team_name', 'user__username']


@admin.register(SelectedTeam)
class SelectedTeamAdmin(admin.ModelAdmin):
    list_display = ['championship', 'player', 'team', 'created_at']
    list_filter = ['championship', 'created_at']
    search_fields = ['championship__title', 'player__team_name', 'team__name']


@admin.register(ChampionshipGroup)
class ChampionshipGroupAdmin(admin.ModelAdmin):
    list_display = ['championship', 'group_name', 'player', 'seed_level', 'created_at']
    list_filter = ['championship', 'group_name', 'seed_level']
    search_fields = ['championship__title', 'player__team_name']

