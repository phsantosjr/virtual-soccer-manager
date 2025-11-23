"""
Custom permissions for Virtual Soccer Manager.
"""
from rest_framework import permissions
from .models import UserRole


class IsAdmin(permissions.BasePermission):
    """
    Permission check for ADMIN role.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Check role from user model
        return request.user.role == UserRole.ADMIN


class IsModerator(permissions.BasePermission):
    """
    Permission check for MODERATOR role.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Check role from user model
        return request.user.role in [UserRole.MODERATOR, UserRole.ADMIN]


class IsAdminOrModerator(permissions.BasePermission):
    """
    Permission check for ADMIN or MODERATOR roles.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Check role from user model
        return request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]

