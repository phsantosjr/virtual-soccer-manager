"""
Unit tests for Profile endpoints
RF-AUTH-008: Upload Avatar (Player Profile)
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()


class ProfileViewSetTests(TestCase):
    """
    Tests for ProfileViewSet endpoints.
    RF-AUTH-008: Upload Avatar (Player Profile)
    """
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.base_url = '/api/v1/perfil/'
        self.avatar_url = f'{self.base_url}avatar/'
        
        # Create users with different roles
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@test.com',
            password='testpass123',
            role='ADMIN'
        )
        self.moderator_user = User.objects.create_user(
            username='moderator',
            email='moderator@test.com',
            password='testpass123',
            role='MODERATOR'
        )
        self.player_user = User.objects.create_user(
            username='player',
            email='player@test.com',
            password='testpass123',
            role='PLAYER'
        )
    
    # RF-AUTH-008: Upload Avatar (Player Profile)
    def test_upload_avatar_unauthenticated(self):
        """Test uploading profile avatar without authentication."""
        response = self.client.put(self.avatar_url, {})
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
    
    def test_upload_avatar_authenticated_player(self):
        """Test uploading profile avatar with PLAYER user (should be allowed)."""
        self.client.force_authenticate(user=self.player_user)
        response = self.client.put(self.avatar_url, {})
        self.assertEqual(response.status_code, status.HTTP_501_NOT_IMPLEMENTED)
    
    def test_upload_avatar_authenticated_admin(self):
        """Test uploading profile avatar with ADMIN user (should be allowed for own profile)."""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.put(self.avatar_url, {})
        self.assertEqual(response.status_code, status.HTTP_501_NOT_IMPLEMENTED)
    
    def test_upload_avatar_authenticated_moderator(self):
        """Test uploading profile avatar with MODERATOR user (should be allowed for own profile)."""
        self.client.force_authenticate(user=self.moderator_user)
        response = self.client.put(self.avatar_url, {})
        self.assertEqual(response.status_code, status.HTTP_501_NOT_IMPLEMENTED)
    
    def test_upload_avatar_not_logged_in(self):
        """Test uploading profile avatar when user is not logged in."""
        response = self.client.put(self.avatar_url, {})
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])

