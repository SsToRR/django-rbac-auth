from access.models import Permission, PermissionScope, Role, RolePermission, UserRole
from accounts.models import User


def bootstrap_access_model():
    admin_role = Role.objects.create(code="admin", name="Administrator", is_system=True)
    user_role = Role.objects.create(code="user", name="User", is_system=True)

    for resource in ["document", "project"]:
        for action in ["read", "create", "update", "delete"]:
            own_permission = Permission.objects.create(
                resource=resource,
                action=action,
                scope=PermissionScope.OWN,
            )
            global_permission = Permission.objects.create(
                resource=resource,
                action=action,
                scope=PermissionScope.GLOBAL,
            )
            RolePermission.objects.create(role=user_role, permission=own_permission)
            RolePermission.objects.create(role=admin_role, permission=global_permission)

    admin = User.objects.create(
        email="admin@test.com",
        first_name="Admin",
        last_name="User",
        middle_name="",
        password_hash="",
    )
    admin.set_password("Admin123!")
    admin.save(update_fields=["password_hash"])

    user = User.objects.create(
        email="user@test.com",
        first_name="Regular",
        last_name="User",
        middle_name="",
        password_hash="",
    )
    user.set_password("User1234!")
    user.save(update_fields=["password_hash"])

    second_user = User.objects.create(
        email="other@test.com",
        first_name="Other",
        last_name="User",
        middle_name="",
        password_hash="",
    )
    second_user.set_password("User1234!")
    second_user.save(update_fields=["password_hash"])

    UserRole.objects.create(user=admin, role=admin_role)
    UserRole.objects.create(user=user, role=user_role)
    UserRole.objects.create(user=second_user, role=user_role)

    return {
        "admin_role": admin_role,
        "user_role": user_role,
        "admin": admin,
        "user": user,
        "second_user": second_user,
    }
