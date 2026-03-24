from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from access.models import AuditLog
from accounts.models import AuthSession
from accounts.serializers import (
    LoginSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
    UserSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.save()
        return Response(
            {
                "access_token": payload["access_token"],
                "expires_at": payload["expires_at"],
                "user": UserSerializer(payload["user"]).data,
            }
        )


class LogoutView(APIView):
    def post(self, request):
        token = request.auth
        AuthSession.objects.filter(
            user=request.user,
            token_hash=AuthSession.hash_token(token),
            invalidated_at__isnull=True,
        ).update(invalidated_at=request.user.updated_at)
        AuditLog.objects.create(
            actor=request.user,
            entity_type="session",
            entity_id=request.user.id,
            action="logout",
            payload={"email": request.user.email},
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data)

    @transaction.atomic
    def delete(self, request):
        request.user.soft_delete()
        request.user.sessions.filter(invalidated_at__isnull=True).update(invalidated_at=request.user.updated_at)
        AuditLog.objects.create(
            actor=request.user,
            entity_type="user",
            entity_id=request.user.id,
            action="soft_delete",
            payload={"email": request.user.email},
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
