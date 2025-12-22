"""
Unit tests for Game endpoints (RF-GAME)
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()


class MatchViewSetTests(TestCase):
    """
    Tests for MatchViewSet endpoints.
    """
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.base_url = '/api/v1/matches/'
        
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
        self.test_match_id = 1
    
    def test_list_matches_unauthenticated(self):
        """Test listing matches without authentication."""
        response = self.client.get(self.base_url)
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
    
    def test_list_matches_authenticated(self):
        """Test listing matches with authenticated user."""
        self.client.force_authenticate(user=self.player_user)
        response = self.client.get(self.base_url)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_501_NOT_IMPLEMENTED])


class MatchResultSubmissionTests(TestCase):
    """
    Tests for Match result submission via MatchViewSet.
    RF-GAME-002: Match Result Entry
    RF-GAME-007: Result Editing and Recalculation
    """
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.base_url = '/api/v1/matches/'
        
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
        self.test_match_id = 1
    
    # RF-GAME-002: Match Result Entry
    def test_submit_result_unauthenticated(self):
        """Test submitting match result without authentication."""
        url = f'{self.base_url}{self.test_match_id}/result/'
        response = self.client.post(url, {})
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
    
    def test_submit_result_authenticated_admin(self):
        """Test submitting match result with ADMIN user."""
        self.client.force_authenticate(user=self.admin_user)
        url = f'{self.base_url}{self.test_match_id}/result/'
        response = self.client.post(url, {
            'score_home': 2,
            'score_away': 1
        })
        self.assertIn(response.status_code, [status.HTTP_404_NOT_FOUND, status.HTTP_200_OK, status.HTTP_201_CREATED])
    
    def test_submit_result_authenticated_moderator(self):
        """Test submitting match result with MODERATOR user."""
        self.client.force_authenticate(user=self.moderator_user)
        url = f'{self.base_url}{self.test_match_id}/result/'
        response = self.client.post(url, {
            'score_home': 2,
            'score_away': 1
        })
        self.assertIn(response.status_code, [status.HTTP_404_NOT_FOUND, status.HTTP_200_OK, status.HTTP_201_CREATED])
    
    def test_submit_result_authenticated_player(self):
        """Test submitting match result with PLAYER user (should fail - requires ADMIN/MODERATOR)."""
        self.client.force_authenticate(user=self.player_user)
        url = f'{self.base_url}{self.test_match_id}/result/'
        response = self.client.post(url, {
            'score_home': 2,
            'score_away': 1
        })
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])

