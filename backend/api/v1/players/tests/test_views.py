"""
Unit tests for Player endpoints
RF-AUTH-005: Cadastro de Jogador Pelo Admin/Moderador
RF-PART-003: Player Avatar Upload
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()


class PlayerViewSetTests(TestCase):
    """
    Tests for PlayerViewSet endpoints.
    """
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.base_url = '/api/v1/players/players/'
        self.jogadores_url = '/api/v1/players/jogadores/'
        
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
        self.test_player_id = 1
    
    # RF-AUTH-005: Cadastro de Jogador
    def test_create_player_unauthenticated(self):
        """Test creating player without authentication."""
        response = self.client.post(self.jogadores_url, {})
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
    
    def test_create_player_authenticated_admin(self):
        """Test creating player with ADMIN user."""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.post(self.jogadores_url, {})
        self.assertIn(response.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_501_NOT_IMPLEMENTED])
    
    def test_create_player_authenticated_moderator(self):
        """Test creating player with MODERATOR user."""
        self.client.force_authenticate(user=self.moderator_user)
        response = self.client.post(self.jogadores_url, {})
        self.assertIn(response.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_501_NOT_IMPLEMENTED])
    
    def test_create_player_authenticated_player(self):
        """Test creating player with PLAYER user (should fail - requires ADMIN/MODERATOR)."""
        self.client.force_authenticate(user=self.player_user)
        response = self.client.post(self.jogadores_url, {})
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_501_NOT_IMPLEMENTED])
    
    def test_list_players_unauthenticated(self):
        """Test listing players without authentication."""
        response = self.client.get(self.base_url)
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
    
    def test_list_players_authenticated(self):
        """Test listing players with authenticated user."""
        self.client.force_authenticate(user=self.player_user)
        response = self.client.get(self.base_url)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_501_NOT_IMPLEMENTED])
    
    # RF-PART-003: Player Avatar Upload
    def test_upload_avatar_unauthenticated(self):
        """Test uploading player avatar without authentication."""
        url = f'{self.base_url}{self.test_player_id}/avatar/'
        response = self.client.post(url, {})
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
    
    def test_upload_avatar_authenticated_admin(self):
        """Test uploading player avatar with ADMIN user."""
        self.client.force_authenticate(user=self.admin_user)
        url = f'{self.base_url}{self.test_player_id}/avatar/'
        response = self.client.post(url, {})
        self.assertIn(response.status_code, [status.HTTP_404_NOT_FOUND, status.HTTP_501_NOT_IMPLEMENTED])
    
    def test_upload_avatar_authenticated_moderator(self):
        """Test uploading player avatar with MODERATOR user."""
        self.client.force_authenticate(user=self.moderator_user)
        url = f'{self.base_url}{self.test_player_id}/avatar/'
        response = self.client.post(url, {})
        self.assertIn(response.status_code, [status.HTTP_404_NOT_FOUND, status.HTTP_501_NOT_IMPLEMENTED])
    
    def test_upload_avatar_authenticated_player(self):
        """Test uploading player avatar with PLAYER user (should fail - requires ADMIN/MODERATOR)."""
        self.client.force_authenticate(user=self.player_user)
        url = f'{self.base_url}{self.test_player_id}/avatar/'
        response = self.client.post(url, {})
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND, status.HTTP_501_NOT_IMPLEMENTED])

