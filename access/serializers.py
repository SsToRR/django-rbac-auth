from rest_framework import serializers

from access.models import AuditLog, Permission, Role, RolePermission, UserPermission, UserRole
from accounts.models import User


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "resource", "action", "scope", "description", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class RoleSerializer(serializers.ModelSerializer):
    permission_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
    )
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = [
            "id",
            "code",
            "name",
            "description",
            "is_system",
            "permissions",
            "permission_ids",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_permissions(self, obj):
        permissions = [rp.permission for rp in obj.role_permissions.select_related("permission")]
        return PermissionSerializer(permissions, many=True).data

    def _sync_permissions(self, role, permission_ids):
        RolePermission.objects.filter(role=role).exclude(permission_id__in=permission_ids).delete()
        existing_ids = set(RolePermission.objects.filter(role=role).values_list("permission_id", flat=True))
        to_create = [
            RolePermission(role=role, permission_id=permission_id)
            for permission_id in permission_ids
            if permission_id not in existing_ids
        ]
        if to_create:
            RolePermission.objects.bulk_create(to_create)

    def create(self, validated_data):
        permission_ids = validated_data.pop("permission_ids", [])
        role = super().create(validated_data)
        self._sync_permissions(role, permission_ids)
        return role

    def update(self, instance, validated_data):
        permission_ids = validated_data.pop("permission_ids", None)
        role = super().update(instance, validated_data)
        if permission_ids is not None:
            self._sync_permissions(role, permission_ids)
        return role


class UserAssignmentSerializer(serializers.Serializer):
    role_ids = serializers.ListField(child=serializers.IntegerField(), required=False)
    permission_ids = serializers.ListField(child=serializers.IntegerField(), required=False)

    def to_representation(self, instance):
        return {
            "id": instance.id,
            "email": instance.email,
            "role_ids": list(instance.user_roles.values_list("role_id", flat=True)),
            "permission_ids": list(instance.user_permissions.values_list("permission_id", flat=True)),
        }

    def update(self, instance, validated_data):
        role_ids = validated_data.get("role_ids")
        permission_ids = validated_data.get("permission_ids")

        if role_ids is not None:
            UserRole.objects.filter(user=instance).exclude(role_id__in=role_ids).delete()
            existing_role_ids = set(instance.user_roles.values_list("role_id", flat=True))
            UserRole.objects.bulk_create(
                [
                    UserRole(user=instance, role_id=role_id)
                    for role_id in role_ids
                    if role_id not in existing_role_ids
                ]
            )

        if permission_ids is not None:
            UserPermission.objects.filter(user=instance).exclude(permission_id__in=permission_ids).delete()
            existing_permission_ids = set(instance.user_permissions.values_list("permission_id", flat=True))
            UserPermission.objects.bulk_create(
                [
                    UserPermission(user=instance, permission_id=permission_id)
                    for permission_id in permission_ids
                    if permission_id not in existing_permission_ids
                ]
            )

        actor = self.context["request"].user
        AuditLog.objects.create(
            actor=actor,
            entity_type="user_assignment",
            entity_id=instance.id,
            action="assignment_update",
            payload={
                "role_ids": role_ids,
                "permission_ids": permission_ids,
            },
        )
        return instance


class AdminUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "middle_name", "is_active"]
