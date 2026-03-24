from datetime import timedelta
import uuid

import jwt
from django.conf import settings
from django.utils import timezone


def build_access_token(*, user_id, session_jti):
    expires_at = timezone.now() + timedelta(minutes=settings.JWT_ACCESS_TTL_MINUTES)
    payload = {
        "sub": str(user_id),
        "jti": str(session_jti),
        "type": "access",
        "exp": int(expires_at.timestamp()),
        "iat": int(timezone.now().timestamp()),
    }
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, expires_at


def decode_token(token):
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])


def generate_session_jti():
    return uuid.uuid4()
