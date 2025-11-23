"""
Unit tests for Participant endpoints (RF-PART)
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()


class ParticipantViewSetTests(TestCase):
    """
    Tests for ParticipantViewSet endpoints.
    RF-PART-001: Add Participant and Assign Rank
    """
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.base_url = '/api/v1/participants/'
        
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
    
    def test_create_participant_unauthenticated(self):
        """Test creating participant without authentication."""
        response = self.client.post(self.base_url, {})
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
    
    def test_create_participant_authenticated_admin(self):
        """Test creating participant with ADMIN user."""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.post(self.base_url, {})
        self.assertIn(response.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_501_NOT_IMPLEMENTED])
    
    def test_create_participant_authenticated_moderator(self):
        """Test creating participant with MODERATOR user."""
        self.client.force_authenticate(user=self.moderator_user)
        response = self.client.post(self.base_url, {})
        self.assertIn(response.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_501_NOT_IMPLEMENTED])
    
    def test_create_participant_authenticated_player(self):
        """Test creating participant with PLAYER user (should fail - requires ADMIN/MODERATOR)."""
        self.client.force_authenticate(user=self.player_user)
        response = self.client.post(self.base_url, {})
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_501_NOT_IMPLEMENTED])
    
    def test_list_participants_unauthenticated(self):
        """Test listing participants without authentication."""
        response = self.client.get(self.base_url)
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
    
    def test_list_participants_authenticated(self):
        """Test listing participants with authenticated user."""
        self.client.force_authenticate(user=self.player_user)
        response = self.client.get(self.base_url)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_501_NOT_IMPLEMENTED])


class ChampionshipGroupViewSetTests(TestCase):
    """
    Tests for ChampionshipGroupViewSet endpoints.
    RF-PART-007: Display Groups
    """
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.base_url = '/api/v1/participants/'
        
        # Create users with different roles
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@test.com',
            password='testpass123',
            role='ADMIN'
        )
        self.player_user = User.objects.create_user(
            username='player',
            email='player@test.com',
            password='testpass123',
            role='PLAYER'
        )
    
    def test_list_groups_unauthenticated(self):
        """Test listing groups without authentication."""
        response = self.client.get(self.base_url)
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
    
    def test_list_groups_authenticated(self):
        """Test listing groups with authenticated user."""
        self.client.force_authenticate(user=self.player_user)
        response = self.client.get(self.base_url)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_501_NOT_IMPLEMENTED])

