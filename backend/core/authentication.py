"""
Auth0 JWT Authentication for Django Rest Framework.
"""
import jwt
import requests
import time
import threading
from rest_framework import authentication, exceptions
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()

# Cache in-memory para evitar chamadas repetidas à API UserInfo do Auth0
# Estrutura: {auth0_id: {'userinfo': {...}, 'timestamp': float, 'rate_limited_until': float}}
_userinfo_cache = {}
_cache_lock = threading.Lock()
CACHE_TTL = 3600  # Cache por 1 hora
RATE_LIMIT_BACKOFF = 300  # Não tentar novamente por 5 minutos após receber 429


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
            # Validate AUTH0_DOMAIN is configured
            if not settings.AUTH0_DOMAIN:
                raise exceptions.AuthenticationFailed('AUTH0_DOMAIN not configured')
            
            # Get Auth0 public key
            jwks_url = f'https://{settings.AUTH0_DOMAIN}/.well-known/jwks.json'
            try:
                jwks_response = requests.get(jwks_url, timeout=10)
                jwks_response.raise_for_status()
                jwks = jwks_response.json()
            except requests.RequestException as e:
                raise exceptions.AuthenticationFailed(f'Failed to fetch JWKS: {str(e)}')
            
            if 'keys' not in jwks:
                raise exceptions.AuthenticationFailed('Invalid JWKS response: missing keys')
            
            # Decode token header
            try:
                unverified_header = jwt.get_unverified_header(token)
            except jwt.DecodeError as e:
                raise exceptions.AuthenticationFailed(f'Invalid token format: {str(e)}')
            
            # Check token algorithm
            token_alg = unverified_header.get('alg', '')
            
            # If token uses "dir" algorithm (direct/symmetric), it means no audience was provided
            # This is not recommended for production but we'll handle it
            if token_alg == 'dir':
                if not settings.AUTH0_AUDIENCE:
                    # Token is using direct encryption (no audience)
                    # This happens when Auth0 returns a token without audience
                    # We need to decode it differently - but this is not secure for API tokens
                    raise exceptions.AuthenticationFailed(
                        'Token uses "dir" algorithm. Please configure AUTH0_AUDIENCE in backend '
                        'and create an API in Auth0, then use the API identifier as VITE_AUTH0_AUDIENCE in frontend.'
                    )
                else:
                    raise exceptions.AuthenticationFailed(
                        'Token uses "dir" algorithm but AUTH0_AUDIENCE is configured. '
                        'Please ensure frontend is requesting token with the correct audience.'
                    )
            
            # Check if 'kid' exists in header (required for RS256 tokens)
            if 'kid' not in unverified_header:
                raise exceptions.AuthenticationFailed(
                    'Token header missing "kid" (Key ID). '
                    'This usually means the token is not a valid RS256 JWT from Auth0. '
                    'Please ensure you are using an access token with audience configured.'
                )
            
            # Find matching key
            rsa_key = {}
            for key in jwks['keys']:
                if key.get('kid') == unverified_header['kid']:
                    rsa_key = {
                        'kty': key['kty'],
                        'kid': key['kid'],
                        'use': key.get('use', 'sig'),
                        'n': key['n'],
                        'e': key['e']
                    }
                    break
            
            if not rsa_key:
                raise exceptions.AuthenticationFailed(f'No matching key found for kid: {unverified_header["kid"]}')
            
            if rsa_key:
                # Use jose library for JWT decoding - it has better JWK support
                from jose import jwt as jose_jwt
                
                # Prepare algorithms list
                algorithms = settings.AUTH0_ALGORITHMS if isinstance(settings.AUTH0_ALGORITHMS, list) else [settings.AUTH0_ALGORITHMS]
                
                # Decode and verify token using jose (better JWK support)
                try:
                    payload = jose_jwt.decode(
                        token,
                        jwks,  # Pass entire JWKS object - jose handles key selection automatically
                        algorithms=algorithms,
                        audience=settings.AUTH0_AUDIENCE if settings.AUTH0_AUDIENCE else None,
                        issuer=f'https://{settings.AUTH0_DOMAIN}/',
                        options={
                            'verify_signature': True,
                            'verify_exp': True,
                            'verify_iat': True,
                            'verify_aud': bool(settings.AUTH0_AUDIENCE),
                            'verify_iss': True,
                        }
                    )
                except jose_jwt.ExpiredSignatureError:
                    raise exceptions.AuthenticationFailed('Token has expired')
                except jose_jwt.JWTClaimsError as e:
                    raise exceptions.AuthenticationFailed(f'Token claims error: {str(e)}')
                except jose_jwt.JWTError as e:
                    error_msg = str(e)
                    if 'Algorithm not supported' in error_msg or 'algorithm' in error_msg.lower():
                        algorithms_str = ', '.join(algorithms) if isinstance(algorithms, list) else str(algorithms)
                        raise exceptions.AuthenticationFailed(
                            f'Algorithm error: {error_msg}. '
                            f'Token algorithm: {token_alg}, Expected: {algorithms_str}. '
                            f'Make sure python-jose[cryptography] is installed: pip install "python-jose[cryptography]"'
                        )
                    raise exceptions.AuthenticationFailed(f'JWT error: {str(e)}')
                except Exception as e:
                    # Fallback: try with PyJWT if jose fails
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.warning(f"Jose failed, attempting PyJWT fallback: {str(e)}")
                    
                    # Convert JWK to RSA public key for PyJWT fallback
                    from cryptography.hazmat.primitives.asymmetric import rsa
                    from cryptography.hazmat.primitives import serialization
                    from cryptography.hazmat.backends import default_backend
                    from jose.utils import base64url_decode
                    
                    try:
                        # Decode n and e from base64url
                        n_str = rsa_key['n']
                        e_str = rsa_key['e']
                        n_bytes = base64url_decode(n_str.encode('utf-8') if isinstance(n_str, str) else n_str)
                        e_bytes = base64url_decode(e_str.encode('utf-8') if isinstance(e_str, str) else e_str)
                        
                        # Convert to integers
                        n = int.from_bytes(n_bytes, 'big')
                        e = int.from_bytes(e_bytes, 'big')
                        
                        # Create RSA public key object
                        rsa_public_key = rsa.RSAPublicNumbers(e, n).public_key(default_backend())
                        
                        # Serialize to PEM format
                        public_key_pem = rsa_public_key.public_bytes(
                            encoding=serialization.Encoding.PEM,
                            format=serialization.PublicFormat.SubjectPublicKeyInfo
                        )
                        public_key = public_key_pem.decode('utf-8')
                        
                        # Try PyJWT as fallback
                        payload = jwt.decode(
                            token,
                            public_key,
                            algorithms=algorithms,
                            audience=settings.AUTH0_AUDIENCE if settings.AUTH0_AUDIENCE else None,
                            issuer=f'https://{settings.AUTH0_DOMAIN}/',
                            options={
                                'verify_signature': True,
                                'verify_exp': True,
                                'verify_iat': True,
                                'verify_aud': bool(settings.AUTH0_AUDIENCE),
                                'verify_iss': True,
                            }
                        )
                    except Exception as pyjwt_error:
                        raise exceptions.AuthenticationFailed(f'Token validation failed: {str(e)} (PyJWT fallback also failed: {str(pyjwt_error)})')
                
                # Extract user information from token payload
                auth0_id = payload.get('sub')  # e.g., "google-oauth2|107032184842734600919"
                email = payload.get('email', '')
                name = payload.get('name', '')
                given_name = payload.get('given_name', '')
                family_name = payload.get('family_name', '')
                nickname = payload.get('nickname', '')
                picture = payload.get('picture', '')
                
                # Import logging for debug
                import logging
                logger = logging.getLogger(__name__)
                
                # Log all payload data for debugging
                logger.info(f'🔐 Auth payload received - auth0_id: {auth0_id}, email: {email}, name: {name}, given_name: {given_name}, family_name: {family_name}, picture: {picture}')
                logger.info(f'📋 Full payload keys: {list(payload.keys())}')
                logger.info(f'📋 Full payload (sanitized): { {k: v for k, v in payload.items() if k not in ["iat", "exp", "aud", "iss", "sub"]} }')
                
                # If user info is missing from token, try to fetch from Auth0 UserInfo API
                # Use cache to avoid rate limiting
                if not email and not name and not given_name and not picture:
                    current_time = time.time()
                    should_fetch = False
                    cached_userinfo = None
                    
                    # Check cache first
                    with _cache_lock:
                        cached_data = _userinfo_cache.get(auth0_id)
                        
                        # Check if we're rate limited
                        if cached_data and cached_data.get('rate_limited_until', 0) > current_time:
                            # Still rate limited, skip API call
                            logger.debug(f'⏸️ Skipping UserInfo API call for {auth0_id} - rate limited until {cached_data["rate_limited_until"]}')
                            cached_userinfo = cached_data.get('userinfo')
                        # Check if we have valid cached data
                        elif cached_data and cached_data.get('timestamp', 0) + CACHE_TTL > current_time:
                            # Use cached data
                            cached_userinfo = cached_data.get('userinfo', {})
                            logger.debug(f'✅ Using cached UserInfo for {auth0_id}')
                        else:
                            # Need to fetch from API
                            should_fetch = True
                            logger.debug(f'📡 Fetching UserInfo from Auth0 API for {auth0_id}')
                    
                    # Use cached data if available
                    if cached_userinfo:
                        email = email or cached_userinfo.get('email', '')
                        name = name or cached_userinfo.get('name', '')
                        given_name = given_name or cached_userinfo.get('given_name', '')
                        family_name = family_name or cached_userinfo.get('family_name', '')
                        picture = picture or cached_userinfo.get('picture', '')
                    
                    # Only make API call if needed
                    if should_fetch:
                        try:
                            userinfo_url = f'https://{settings.AUTH0_DOMAIN}/userinfo'
                            userinfo_response = requests.get(
                                userinfo_url,
                                headers={'Authorization': f'Bearer {token}'},
                                timeout=10
                            )
                            
                            with _cache_lock:
                                if userinfo_response.status_code == 200:
                                    userinfo = userinfo_response.json()
                                    logger.debug(f'✅ UserInfo API response received for {auth0_id}')
                                    # Update cache
                                    _userinfo_cache[auth0_id] = {
                                        'userinfo': userinfo,
                                        'timestamp': current_time,
                                        'rate_limited_until': 0
                                    }
                                    # Update values from UserInfo if not in token
                                    email = email or userinfo.get('email', '')
                                    name = name or userinfo.get('name', '')
                                    given_name = given_name or userinfo.get('given_name', '')
                                    family_name = family_name or userinfo.get('family_name', '')
                                    picture = picture or userinfo.get('picture', '')
                                elif userinfo_response.status_code == 429:
                                    # Rate limited - set backoff period
                                    rate_limited_until = current_time + RATE_LIMIT_BACKOFF
                                    existing_cache = _userinfo_cache.get(auth0_id, {})
                                    _userinfo_cache[auth0_id] = {
                                        'userinfo': existing_cache.get('userinfo', {}),
                                        'timestamp': existing_cache.get('timestamp', 0),
                                        'rate_limited_until': rate_limited_until
                                    }
                                    logger.warning(
                                        f'⚠️ UserInfo API rate limited (429) for {auth0_id}. '
                                        f'Will retry after {RATE_LIMIT_BACKOFF}s. '
                                        f'Using cached data if available.'
                                    )
                                    # Use cached data if available
                                    if existing_cache.get('userinfo'):
                                        userinfo = existing_cache['userinfo']
                                        email = email or userinfo.get('email', '')
                                        name = name or userinfo.get('name', '')
                                        given_name = given_name or userinfo.get('given_name', '')
                                        family_name = family_name or userinfo.get('family_name', '')
                                        picture = picture or userinfo.get('picture', '')
                                else:
                                    # Other error - log but don't cache error state
                                    logger.warning(
                                        f'⚠️ UserInfo API returned status {userinfo_response.status_code} for {auth0_id}: '
                                        f'{userinfo_response.text[:200]}'
                                    )
                                    # Use cached data if available
                                    existing_cache = _userinfo_cache.get(auth0_id, {})
                                    if existing_cache.get('userinfo'):
                                        userinfo = existing_cache['userinfo']
                                        email = email or userinfo.get('email', '')
                                        name = name or userinfo.get('name', '')
                                        given_name = given_name or userinfo.get('given_name', '')
                                        family_name = family_name or userinfo.get('family_name', '')
                                        picture = picture or userinfo.get('picture', '')
                        except Exception as e:
                            logger.warning(f'⚠️ Failed to fetch user info from Auth0 UserInfo API for {auth0_id}: {str(e)}')
                            # Use cached data if available
                            with _cache_lock:
                                existing_cache = _userinfo_cache.get(auth0_id, {})
                                if existing_cache.get('userinfo'):
                                    userinfo = existing_cache['userinfo']
                                    email = email or userinfo.get('email', '')
                                    name = name or userinfo.get('name', '')
                                    given_name = given_name or userinfo.get('given_name', '')
                                    family_name = family_name or userinfo.get('family_name', '')
                                    picture = picture or userinfo.get('picture', '')
                
                # Try to get user by auth0_id first (this is the primary identifier)
                user = None
                user_created = False
                
                try:
                    user = User.objects.get(auth0_id=auth0_id)
                    logger.info(f'✅ User found by auth0_id: {user.id}, current email: {user.email}, current name: {user.get_full_name()}, role: {user.role}')
                    
                    # Update user fields from token - ALWAYS update when token has data
                    updated = False
                    
                    # Update email if available in token
                    if email:
                        if user.email != email:
                            user.email = email
                            updated = True
                            logger.info(f'  → Email updated: {email}')
                        else:
                            logger.debug(f'  → Email unchanged: {email}')
                    
                    # Update name fields - prioritize given_name/family_name over name
                    if given_name:
                        if user.first_name != given_name:
                            user.first_name = given_name
                            updated = True
                            logger.info(f'  → First name updated from "given_name": {given_name}')
                    elif name:
                        # Split name if given_name not available
                        name_parts = name.split(' ', 1)
                        if len(name_parts) == 2:
                            if user.first_name != name_parts[0]:
                                user.first_name = name_parts[0]
                                updated = True
                                logger.info(f'  → First name updated from "name": {name_parts[0]}')
                        else:
                            if user.first_name != name:
                                user.first_name = name
                                updated = True
                                logger.info(f'  → First name updated from "name": {name}')
                    
                    if family_name:
                        if user.last_name != family_name:
                            user.last_name = family_name
                            updated = True
                            logger.info(f'  → Last name updated from "family_name": {family_name}')
                    elif name:
                        # Try to extract last name from name if family_name not available
                        name_parts = name.split(' ', 1)
                        if len(name_parts) == 2:
                            if user.last_name != name_parts[1]:
                                user.last_name = name_parts[1]
                                updated = True
                                logger.info(f'  → Last name updated from "name": {name_parts[1]}')
                    
                    # Update avatar URL if available in token
                    if picture:
                        if user.avatar_url != picture:
                            user.avatar_url = picture
                            updated = True
                            logger.info(f'  → Avatar URL updated: {picture}')
                        else:
                            logger.debug(f'  → Avatar URL unchanged: {picture}')
                    
                    if updated:
                        user.save()
                        logger.info(f'✅ User fields updated successfully: id={user.id}, email={user.email}, name={user.get_full_name()}, avatar={user.avatar_url}')
                    else:
                        logger.debug(f'  → No updates needed for user {user.id} (all fields already match token)')
                        
                except User.DoesNotExist:
                    # User doesn't exist - check by email as fallback
                    if email:
                        try:
                            user = User.objects.get(email=email)
                            logger.info(f'✅ User found by email: {user.id}, linking auth0_id: {auth0_id}')
                            
                            # Link auth0_id to existing user
                            user.auth0_id = auth0_id
                            updated = False
                            
                            # Update email if available (should match, but update anyway)
                            if email and user.email != email:
                                user.email = email
                                updated = True
                                logger.info(f'  → Email updated: {email}')
                            
                            # Update name fields - prioritize given_name/family_name over name
                            if given_name and user.first_name != given_name:
                                user.first_name = given_name
                                updated = True
                                logger.info(f'  → First name updated from "given_name": {given_name}')
                            elif name:
                                name_parts = name.split(' ', 1)
                                if len(name_parts) == 2:
                                    if user.first_name != name_parts[0]:
                                        user.first_name = name_parts[0]
                                        updated = True
                                        logger.info(f'  → First name updated from "name": {name_parts[0]}')
                                else:
                                    if user.first_name != name:
                                        user.first_name = name
                                        updated = True
                                        logger.info(f'  → First name updated from "name": {name}')
                            
                            if family_name and user.last_name != family_name:
                                user.last_name = family_name
                                updated = True
                                logger.info(f'  → Last name updated from "family_name": {family_name}')
                            elif name:
                                name_parts = name.split(' ', 1)
                                if len(name_parts) == 2 and user.last_name != name_parts[1]:
                                    user.last_name = name_parts[1]
                                    updated = True
                                    logger.info(f'  → Last name updated from "name": {name_parts[1]}')
                            
                            if picture and user.avatar_url != picture:
                                user.avatar_url = picture
                                updated = True
                                logger.info(f'  → Avatar URL updated: {picture}')
                            
                            if updated:
                                user.save()
                                logger.info(f'✅ User linked and updated: id={user.id}, email={user.email}, name={user.get_full_name()}, avatar={user.avatar_url}, role={user.role}')
                            else:
                                user.save()  # Save anyway to persist auth0_id link
                                logger.info(f'✅ User linked (no field updates needed): id={user.id}, email={user.email}, name={user.get_full_name()}, role={user.role}')
                        except User.DoesNotExist:
                            # Create new user with Role PLAYER (default)
                            from .models import UserRole
                            
                            # Generate username from email or nickname
                            if email:
                                username = email.split('@')[0]
                            elif nickname:
                                username = nickname
                            else:
                                username = auth0_id.replace('|', '_').replace('-', '_')
                            
                            # Ensure username is unique
                            base_username = username
                            counter = 1
                            while User.objects.filter(username=username).exists():
                                username = f"{base_username}{counter}"
                                counter += 1
                            
                            # Split name into first_name and last_name
                            first_name = given_name or ''
                            last_name = family_name or ''
                            if name and not first_name:
                                name_parts = name.split(' ', 1)
                                if len(name_parts) == 2:
                                    first_name = name_parts[0]
                                    last_name = name_parts[1]
                                else:
                                    first_name = name
                            
                            logger.info(f'🆕 Creating new user - username: {username}, email: {email}, name: {first_name} {last_name}, auth0_id: {auth0_id}')
                            
                            user = User.objects.create_user(
                                username=username,
                                email=email or '',  # Ensure email is set (even if empty string)
                                auth0_id=auth0_id,
                                first_name=first_name or '',
                                last_name=last_name or '',
                                avatar_url=picture if picture else None,
                                role=UserRole.PLAYER  # Explicitly set to PLAYER for new users
                            )
                            user_created = True
                            logger.info(f'✅ New user created successfully: id={user.id}, username={user.username}, email={user.email}, name={user.get_full_name()}, role={user.role} (PLAYER)')
                    else:
                        # No email in token - create user with minimal info
                        from .models import UserRole
                        username = auth0_id.replace('|', '_').replace('-', '_')
                        base_username = username
                        counter = 1
                        while User.objects.filter(username=username).exists():
                            username = f"{base_username}{counter}"
                            counter += 1
                        
                        # Split name into first_name and last_name
                        first_name = given_name or ''
                        last_name = family_name or ''
                        if name and not first_name:
                            name_parts = name.split(' ', 1)
                            if len(name_parts) == 2:
                                first_name = name_parts[0]
                                last_name = name_parts[1]
                            else:
                                first_name = name
                        
                        logger.info(f'🆕 Creating new user (no email) - username: {username}, name: {first_name} {last_name}, auth0_id: {auth0_id}')
                        
                        user = User.objects.create_user(
                            username=username,
                            email='',  # Will be empty if not in token
                            auth0_id=auth0_id,
                            first_name=first_name or '',
                            last_name=last_name or '',
                            avatar_url=picture if picture else None,
                            role=UserRole.PLAYER  # Explicitly set to PLAYER for new users
                        )
                        user_created = True
                        logger.info(f'✅ New user created successfully (no email): id={user.id}, username={user.username}, name={user.get_full_name()}, role={user.role} (PLAYER)')
                
                # Update role from token ONLY if roles are present in token
                # Otherwise, preserve existing role from database
                from .models import UserRole
                roles_from_token = payload.get('https://vsm.app/roles', [])
                
                if roles_from_token:
                    # Update role from token (prioritizing ADMIN > MODERATOR > PLAYER)
                    old_role = user.role
                    if 'ADMIN' in roles_from_token:
                        user.role = UserRole.ADMIN
                    elif 'MODERATOR' in roles_from_token or 'MODERADOR' in roles_from_token:
                        user.role = UserRole.MODERATOR
                    elif 'PLAYER' in roles_from_token or 'JOGADOR' in roles_from_token:
                        user.role = UserRole.PLAYER
                    
                    if old_role != user.role:
                        user.save()
                        logger.debug(f'Role updated from token: {old_role} -> {user.role}, roles_from_token: {roles_from_token}')
                    else:
                        logger.debug(f'Role unchanged: {user.role}, roles_from_token: {roles_from_token}')
                else:
                    # No roles in token - preserve existing role from database
                    # For new users, role is already set to PLAYER
                    logger.debug(f'No roles in token, preserving existing role: {user.role}')
                
                # Store roles from token in user object for permissions check (if needed)
                user.roles = roles_from_token
                
                # Log final user state for debugging
                logger.debug(f'Final user state - id: {user.id}, email: {user.email}, name: {user.get_full_name()}, role: {user.role}, auth0_id: {user.auth0_id}, created: {user_created}')
                
                return (user, token)
                
        except exceptions.AuthenticationFailed:
            # Re-raise authentication exceptions
            raise
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed('Token has expired')
        except jwt.InvalidTokenError as e:
            raise exceptions.AuthenticationFailed(f'Invalid token: {str(e)}')
        except KeyError as e:
            raise exceptions.AuthenticationFailed(f'Missing required token field: {str(e)}')
        except Exception as e:
            # Log the full error for debugging
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f'Authentication error: {str(e)}', exc_info=True)
            raise exceptions.AuthenticationFailed(f'Authentication failed: {str(e)}')
        
        return None

