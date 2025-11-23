"""
Unit tests for Authentication endpoints (RF-AUTH)
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()


class AuthViewTests(TestCase):
    """
    Tests for AuthView endpoint.
    RF-AUTH-007: Associação de Conta (Jogador Login)
    """
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.url = '/api/v1/auth/link-account/'
        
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
    
    def test_link_account_unauthenticated(self):
        """Test endpoint without authentication."""
        response = self.client.post(self.url, {})
        # Should return 401 or 403 depending on DRF settings
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
    
    def test_link_account_authenticated_admin(self):
        """Test endpoint with authenticated ADMIN user."""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.post(self.url, {})
        # Endpoint returns 501 (not implemented) but should be accessible
        self.assertEqual(response.status_code, status.HTTP_501_NOT_IMPLEMENTED)
    
    def test_link_account_authenticated_moderator(self):
        """Test endpoint with authenticated MODERATOR user."""
        self.client.force_authenticate(user=self.moderator_user)
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, status.HTTP_501_NOT_IMPLEMENTED)
    
    def test_link_account_authenticated_player(self):
        """Test endpoint with authenticated PLAYER user."""
        self.client.force_authenticate(user=self.player_user)
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, status.HTTP_501_NOT_IMPLEMENTED)
    
    def test_link_account_not_logged_in(self):
        """Test endpoint when user is not logged in."""
        response = self.client.post(self.url, {})
        # Should require authentication
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])

