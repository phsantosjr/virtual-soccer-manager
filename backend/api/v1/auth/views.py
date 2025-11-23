"""
Authentication views (RF-AUTH)
"""
from rest_framework import views, status
from rest_framework.response import Response


class AuthView(views.APIView):
    """
    Authentication-related views.
    
    Note: Most authentication is handled by Auth0, but we may need
    some backend endpoints for account linking and validation.
    """
    
    def post(self, request):
        """
        RF-AUTH-007: Associação de Conta (Jogador Login)
        This endpoint can be used for account linking after Auth0 login.
        """
        # TODO: Implement account linking logic
        return Response({'detail': 'Not implemented yet'}, status=status.HTTP_501_NOT_IMPLEMENTED)

