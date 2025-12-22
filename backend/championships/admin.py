from django.contrib import admin
from .models import Country, ChampionshipType, TeamFC25, Championship, ChampionshipModerator


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'country_code', 'continent']
    list_filter = ['continent']
    search_fields = ['name', 'country_code']


@admin.register(ChampionshipType)
class ChampionshipTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'format_type', 'eligibility', 'country', 'continent']
    list_filter = ['format_type', 'eligibility', 'continent']
    search_fields = ['name']


@admin.register(TeamFC25)
class TeamFC25Admin(admin.ModelAdmin):
    list_display = ['name', 'country', 'type']
    list_filter = ['type', 'country']
    search_fields = ['name']


@admin.register(Championship)
class ChampionshipAdmin(admin.ModelAdmin):
    list_display = ['title', 'admin', 'type', 'format', 'status', 'max_participants', 'created_at']
    list_filter = ['status', 'format', 'type']
    search_fields = ['title']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(ChampionshipModerator)
class ChampionshipModeratorAdmin(admin.ModelAdmin):
    list_display = ['championship', 'moderator', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['championship__title', 'moderator__username']

