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


class IsChampionshipOwnerOrModerator(permissions.BasePermission):
    """
    Permission check for championship-specific access.
    Allows access if user is:
    1. Owner (admin) of the championship (regardless of system role)
    2. Active moderator of the championship
    3. Has ADMIN or MODERATOR system role
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            logger.warning(f'IsChampionshipOwnerOrModerator: User not authenticated - user: {request.user}')
            return False
        
        # For detail actions, check if user is owner or moderator of the specific championship
        if hasattr(view, 'kwargs') and view.kwargs.get('pk'):
            try:
                from championships.models import Championship, ChampionshipModerator
                # Get championship directly (don't use get_object() which uses filtered queryset)
                championship_id = view.kwargs.get('pk')
                try:
                    championship = Championship.objects.get(id=championship_id)
                except Championship.DoesNotExist:
                    # Championship doesn't exist, but we'll let the view handle the 404
                    # For permission purposes, return False so the view can handle it properly
                    logger.warning(f'IsChampionshipOwnerOrModerator: Championship {championship_id} not found')
                    return False
                
                # Check if user is owner (admin) of the championship
                is_owner = championship.admin == request.user
                
                # Check if user is moderator of the championship
                is_moderator = ChampionshipModerator.objects.filter(
                    championship=championship,
                    moderator=request.user,
                    is_active=True
                ).exists()
                
                # Also allow if user has ADMIN or MODERATOR system role
                has_system_role = request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]
                
                has_permission = is_owner or is_moderator or has_system_role
                
                logger.debug(
                    f'IsChampionshipOwnerOrModerator: user_id={request.user.id}, '
                    f'championship_id={championship.id}, is_owner={is_owner}, '
                    f'is_moderator={is_moderator}, has_system_role={has_system_role}, '
                    f'has_permission={has_permission}'
                )
                
                return has_permission
            except Exception as e:
                logger.warning(f'IsChampionshipOwnerOrModerator: Error checking permission: {str(e)}')
                # Fallback to system role check
                return request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]
        
        # For list/create actions, fallback to system role check
        has_permission = request.user.role in [UserRole.ADMIN, UserRole.MODERATOR]
        logger.debug(f'IsChampionshipOwnerOrModerator: user_id={request.user.id}, role={request.user.role}, has_permission={has_permission}')
        return has_permission

