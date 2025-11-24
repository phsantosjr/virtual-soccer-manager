"""
API v1 URL Configuration
Organizes all endpoints according to the documentation.

Endpoint Structure:
- Championships: /api/v1/championships/
- Participants: /api/v1/championships/{id}/participants/
- Games: /api/v1/matches/ and /api/v1/championships/{id}/...
- Players: /api/v1/players/ and /api/v1/jogadores/
- Profile: /api/v1/perfil/
"""
from django.urls import path, include

urlpatterns = [
    # Championships endpoints (includes nested endpoints for participants and games)
    path('championships/', include('api.v1.championships.urls')),
    
    # Matches endpoints
    path('matches/', include('api.v1.games.urls')),
    
    # Participants endpoints
    path('participants/', include('api.v1.participants.urls')),
    
    # Players endpoints
    path('players/', include('api.v1.players.urls')),
    path('jogadores/', include('api.v1.players.urls')),  # Alias for Portuguese endpoint
    
    # Profile endpoints
    path('perfil/', include('api.v1.profile.urls')),
    
    # Teams endpoints
    path('teams/', include('api.v1.teams.urls')),
]

