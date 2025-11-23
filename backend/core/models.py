"""
Core models for Virtual Soccer Manager.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class UserRole(models.TextChoices):
    ADMIN = 'ADMIN', 'Admin'
    MODERATOR = 'MODERATOR', 'Moderator'
    PLAYER = 'PLAYER', 'Player'


class User(AbstractUser):
    """
    Custom User model extending Django's AbstractUser.
    This is the main User model for the Virtual Soccer Manager system.
    """
    # Auth0 integration
    auth0_id = models.CharField(
        max_length=255,
        unique=True,
        blank=True,
        null=True,
        help_text="Auth0 user identifier (sub claim from JWT)"
    )
    
    # User role (can be stored locally or synced from Auth0)
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.PLAYER,
        help_text="User role in the system"
    )
    
    # Additional profile fields
    avatar_url = models.URLField(
        max_length=512,
        blank=True,
        null=True,
        help_text="URL to user's avatar image"
    )
    
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="User phone number"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['auth0_id']),
            models.Index(fields=['email']),
            models.Index(fields=['role']),
        ]
    
    def __str__(self):
        return self.username or self.email or f"User {self.id}"
    
    @property
    def is_admin(self):
        """Check if user has ADMIN role."""
        return self.role == UserRole.ADMIN
    
    @property
    def is_moderator(self):
        """Check if user has MODERATOR role."""
        return self.role == UserRole.MODERATOR
    
    @property
    def is_player(self):
        """Check if user has PLAYER role."""
        return self.role == UserRole.PLAYER
    
    def has_role(self, *roles):
        """Check if user has any of the specified roles."""
        return self.role in roles
    
    def get_display_name(self):
        """Get display name for the user."""
        if self.get_full_name():
            return self.get_full_name()
        return self.username or self.email or f"User {self.id}"

