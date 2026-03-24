from uuid import UUID

import jwt
from django.utils import timezone
from rest_framework import authentication, exceptions

from accounts.jwt import decode_token
from accounts.models import AuthSession


class JWTAuthentication(authentication.BaseAuthentication):
    keyword = "Bearer"

    def authenticate_header(self, request):
        return self.keyword

    def authenticate(self, request):
        header = authentication.get_authorization_header(request).decode("utf-8")
        if not header:
            return None

        parts = header.split()
        if len(parts) != 2 or parts[0] != self.keyword:
            raise exceptions.AuthenticationFailed("Invalid authorization header.")

        token = parts[1]
        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError as exc:
            raise exceptions.AuthenticationFailed("Token has expired.") from exc
        except jwt.PyJWTError as exc:
            raise exceptions.AuthenticationFailed("Invalid token.") from exc

        user_id = payload.get("sub")
        session_jti = payload.get("jti")
        if not user_id or not session_jti:
            raise exceptions.AuthenticationFailed("Invalid token payload.")

        try:
            session = AuthSession.objects.select_related("user").get(
                jti=UUID(session_jti),
                token_hash=AuthSession.hash_token(token),
                invalidated_at__isnull=True,
                expires_at__gt=timezone.now(),
            )
        except AuthSession.DoesNotExist as exc:
            raise exceptions.AuthenticationFailed("Session is no longer active.") from exc

        user = session.user
        if not user.is_active:
            raise exceptions.AuthenticationFailed("User account is inactive.")

        if str(user.id) != str(user_id):
            raise exceptions.AuthenticationFailed("Invalid token subject.")

        return user, token
