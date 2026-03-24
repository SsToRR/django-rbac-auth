from rest_framework import mixins, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from access.models import Permission, Role
from access.permissions import IsAdminAccessManager
from access.serializers import (
    AdminUserSerializer,
    PermissionSerializer,
    RoleSerializer,
    UserAssignmentSerializer,
)
from accounts.models import User


class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminAccessManager]


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminAccessManager]

    def get_queryset(self):
        queryset = super().get_queryset()
        for role in queryset:
            role.resolved_permissions = [rp.permission for rp in role.role_permissions.select_related("permission")]
        return queryset


class UserAccessViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = User.objects.filter(is_active=True)
    serializer_class = AdminUserSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminAccessManager]

    @action(detail=True, methods=["get", "patch"], url_path="assignments")
    def assignments(self, request, pk=None):
        user = self.get_object()
        serializer = UserAssignmentSerializer(
            user,
            data=request.data or None,
            partial=True,
            context={"request": request},
        )
        if request.method.lower() == "patch":
            serializer.is_valid(raise_exception=True)
            serializer.save()
        return Response(serializer.data)
