from django.db import models

from accounts.models import TimeStampedModel, User


class PermissionScope(models.TextChoices):
    GLOBAL = "global", "Global"
    OWN = "own", "Own"


class Permission(TimeStampedModel):
    resource = models.CharField(max_length=64)
    action = models.CharField(max_length=64)
    scope = models.CharField(max_length=10, choices=PermissionScope.choices)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        unique_together = ("resource", "action", "scope")
        ordering = ["resource", "action", "scope"]

    def __str__(self):
        return f"{self.resource}:{self.action}:{self.scope}"


class Role(TimeStampedModel):
    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255, blank=True)
    is_system = models.BooleanField(default=False)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return self.code


class RolePermission(TimeStampedModel):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="permission_roles",
    )

    class Meta:
        unique_together = ("role", "permission")


class UserRole(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_users")

    class Meta:
        unique_together = ("user", "role")


class UserPermission(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_permissions")
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="permission_users",
    )

    class Meta:
        unique_together = ("user", "permission")


class AuditLog(models.Model):
    actor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    entity_type = models.CharField(max_length=64)
    entity_id = models.PositiveBigIntegerField()
    action = models.CharField(max_length=64)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
