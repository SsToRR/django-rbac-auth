from access.models import PermissionScope, UserPermission


def user_has_permission(user, resource, action, *, obj=None):
    if not getattr(user, "is_authenticated", False):
        return False

    if _has_permission(user, resource, action, PermissionScope.GLOBAL):
        return True

    if obj is not None and getattr(obj, "owner_id", None) == user.id:
        return _has_permission(user, resource, action, PermissionScope.OWN)

    return False


def user_can_access_owned_resources(user, resource, action):
    return _has_permission(user, resource, action, PermissionScope.OWN) or _has_permission(
        user, resource, action, PermissionScope.GLOBAL
    )


def _has_permission(user, resource, action, scope):
    direct_permission_exists = UserPermission.objects.filter(
        user=user,
        permission__resource=resource,
        permission__action=action,
        permission__scope=scope,
    ).exists()
    if direct_permission_exists:
        return True

    return user.user_roles.filter(
        role__role_permissions__permission__resource=resource,
        role__role_permissions__permission__action=action,
        role__role_permissions__permission__scope=scope,
    ).exists()
