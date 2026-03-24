from django.core.management.base import BaseCommand
from django.db import transaction

from access.models import Permission, PermissionScope, Role, RolePermission, UserPermission, UserRole
from accounts.models import User
from resources.models import Document, Project


class Command(BaseCommand):
    help = "Seed demo roles, permissions, users and resources."

    @transaction.atomic
    def handle(self, *args, **options):
        permissions = self._create_permissions()
        roles = self._create_roles(permissions)
        users = self._create_users()
        self._assign_roles(users, roles)
        self._create_resources(users)
        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))

    def _create_permissions(self):
        permissions = {}
        for resource in ["document", "project"]:
            for action in ["read", "create", "update", "delete"]:
                for scope in [PermissionScope.GLOBAL, PermissionScope.OWN]:
                    permission, _ = Permission.objects.get_or_create(
                        resource=resource,
                        action=action,
                        scope=scope,
                        defaults={
                            "description": f"{action} {scope} {resource}",
                        },
                    )
                    permissions[(resource, action, scope)] = permission

        for resource in ["permission", "role", "user_assignment"]:
            for action in ["read", "create", "update", "delete"]:
                permission, _ = Permission.objects.get_or_create(
                    resource=resource,
                    action=action,
                    scope=PermissionScope.GLOBAL,
                    defaults={"description": f"{action} {resource}"},
                )
                permissions[(resource, action, PermissionScope.GLOBAL)] = permission

        return permissions

    def _create_roles(self, permissions):
        admin_role, _ = Role.objects.get_or_create(
            code="admin",
            defaults={"name": "Administrator", "description": "System administrator", "is_system": True},
        )
        user_role, _ = Role.objects.get_or_create(
            code="user",
            defaults={"name": "User", "description": "Regular user", "is_system": True},
        )

        admin_permission_ids = [
            permission.id
            for key, permission in permissions.items()
            if key[2] == PermissionScope.GLOBAL
        ]
        user_permission_ids = [
            permissions[(resource, action, PermissionScope.OWN)].id
            for resource in ["document", "project"]
            for action in ["read", "create", "update", "delete"]
        ]

        self._sync_role_permissions(admin_role, admin_permission_ids)
        self._sync_role_permissions(user_role, user_permission_ids)
        return {"admin": admin_role, "user": user_role}

    def _create_users(self):
        demo_users = [
            ("admin@example.com", "Admin123!", "System", "Admin", "Lead"),
            ("user1@example.com", "User1234!", "Ivan", "Petrov", "Sergeevich"),
            ("user2@example.com", "User1234!", "Anna", "Sidorova", ""),
            ("user3@example.com", "User1234!", "Oleg", "Smirnov", ""),
            ("user4@example.com", "User1234!", "Maria", "Volkova", ""),
        ]

        users = {}
        for email, password, first_name, last_name, middle_name in demo_users:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "middle_name": middle_name,
                    "phone_number": "",
                    "job_title": "",
                    "password_hash": "",
                },
            )
            if created or not user.password_hash:
                user.set_password(password)
                user.save(update_fields=["password_hash"])
            users[email] = user
        return users

    def _assign_roles(self, users, roles):
        for email, user in users.items():
            target_role = roles["admin"] if email == "admin@example.com" else roles["user"]
            UserRole.objects.get_or_create(user=user, role=target_role)

    def _create_resources(self, users):
        for index, user in enumerate(users.values(), start=1):
            Document.objects.get_or_create(
                owner=user,
                title=f"Document {index}",
                defaults={
                    "description": f"Demo document for {user.email}",
                    "category": "demo",
                },
            )
            Project.objects.get_or_create(
                owner=user,
                title=f"Project {index}",
                defaults={
                    "description": f"Demo project for {user.email}",
                    "status": "active" if index == 1 else "draft",
                },
            )

    def _sync_role_permissions(self, role, permission_ids):
        RolePermission.objects.filter(role=role).exclude(permission_id__in=permission_ids).delete()
        existing = set(RolePermission.objects.filter(role=role).values_list("permission_id", flat=True))
        RolePermission.objects.bulk_create(
            [
                RolePermission(role=role, permission_id=permission_id)
                for permission_id in permission_ids
                if permission_id not in existing
            ]
        )
