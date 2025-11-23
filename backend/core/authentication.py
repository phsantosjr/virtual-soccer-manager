"""
Auth0 JWT Authentication for Django Rest Framework.
"""
import jwt
import requests
from rest_framework import authentication, exceptions
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()


class Auth0JWTAuthentication(authentication.BaseAuthentication):
    """
    Custom authentication class for Auth0 JWT tokens.
    """
    
    def authenticate(self, request):
        """
        Authenticate the request using Auth0 JWT token.
        """
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header:
            return None
        
        try:
            token = auth_header.split(' ')[1]  # Remove 'Bearer ' prefix
        except IndexError:
            return None
        
        try:
            # Get Auth0 public key
            jwks_url = f'https://{settings.AUTH0_DOMAIN}/.well-known/jwks.json'
            jwks = requests.get(jwks_url).json()
            
            # Decode token
            unverified_header = jwt.get_unverified_header(token)
            rsa_key = {}
            for key in jwks['keys']:
                if key['kid'] == unverified_header['kid']:
                    rsa_key = {
                        'kty': key['kty'],
                        'kid': key['kid'],
                        'use': key['use'],
                        'n': key['n'],
                        'e': key['e']
                    }
            
            if rsa_key:
                from jwt.algorithms import RSAAlgorithm
                public_key = RSAAlgorithm.from_jwk(rsa_key)
                
                payload = jwt.decode(
                    token,
                    public_key,
                    algorithms=settings.AUTH0_ALGORITHMS,
                    audience=settings.AUTH0_AUDIENCE,
                    issuer=f'https://{settings.AUTH0_DOMAIN}/'
                )
                
                # Get or create user
                auth0_id = payload.get('sub')
                email = payload.get('email', '')
                
                # Try to get user by auth0_id first, then by email
                try:
                    user = User.objects.get(auth0_id=auth0_id)
                except User.DoesNotExist:
                    try:
                        user = User.objects.get(email=email)
                        # Link auth0_id to existing user
                        user.auth0_id = auth0_id
                        user.save()
                    except User.DoesNotExist:
                        # Create new user
                        username = email.split('@')[0] if email else auth0_id
                        # Ensure username is unique
                        base_username = username
                        counter = 1
                        while User.objects.filter(username=username).exists():
                            username = f"{base_username}{counter}"
                            counter += 1
                        
                        user = User.objects.create_user(
                            username=username,
                            email=email,
                            auth0_id=auth0_id
                        )
                
                # Update role from token if present
                from .models import UserRole
                roles_from_token = payload.get('https://vsm.app/roles', [])
                if roles_from_token:
                    # Use the first role found, prioritizing ADMIN > MODERATOR > PLAYER
                    if 'ADMIN' in roles_from_token:
                        user.role = UserRole.ADMIN
                    elif 'MODERATOR' in roles_from_token or 'MODERADOR' in roles_from_token:
                        user.role = UserRole.MODERATOR
                    elif 'PLAYER' in roles_from_token or 'JOGADOR' in roles_from_token:
                        user.role = UserRole.PLAYER
                    user.save()
                
                # Store roles from token in user object for permissions check
                user.roles = roles_from_token
                
                return (user, token)
                
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed('Token has expired')
        except jwt.InvalidTokenError:
            raise exceptions.AuthenticationFailed('Invalid token')
        except Exception as e:
            raise exceptions.AuthenticationFailed(f'Authentication failed: {str(e)}')
        
        return None

