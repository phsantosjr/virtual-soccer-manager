"""
Custom permissions for Virtual Soccer Manager.
"""
import logging
from rest_framework import permissions
from .models import UserRole

logger = logging.getLogger(__name__)


class IsAdmin(permissions.BasePermission):
    """
    Permission check for ADMIN role.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            logger.warning(f'IsAdmin: User not authenticated - user: {request.user}')
            return False
        
        # Check role from user model
        has_permission = request.user.role == UserRole.ADMIN
        logger.debug(f'IsAdmin: user_id={request.user.id}, email={request.user.email}, role={request.user.role}, has_permission={has_permission}')
        return has_permission


class IsModerator(permissions.BasePermission):
    """
    Permission check for MODERATOR role.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            logger.warning(f'IsModerator: User not authenticated - user: {request.user}')
            return False
        
        # Check role from user model
        has_permission = request.user.role in [UserRole.MODERATOR, UserRole.ADMIN]
        logger.debug(f'IsModerator: user_id={request.user.id}, email={request.user.email}, role={request.user.role}, has_permission={has_permission}')
        return has_permission


class IsAdminOrModerator(permissions.BasePermission):
    """
    Permission check for ADMIN or MODERATOR roles.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            logger.warning(f'IsAdminOrModerator: User not authenticated - user: {request.user}')
            return False
        
        # Check role from user model
        has_permission = request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]
        logger.debug(f'IsAdminOrModerator: user_id={request.user.id}, email={request.user.email}, role={request.user.role}, has_permission={has_permission}')
        return has_permission

