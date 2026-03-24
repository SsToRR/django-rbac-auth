from rest_framework.permissions import BasePermission

from access.services import user_can_access_owned_resources, user_has_permission


class IsAdminAccessManager(BasePermission):
    message = "Administrator role is required."

    def has_permission(self, request, view):
        if not getattr(request.user, "is_authenticated", False):
            return False
        return request.user.user_roles.filter(role__code="admin").exists()


class ResourcePermission(BasePermission):
    message = "You do not have permission to access this resource."
    action_map = {
        "GET": "read",
        "POST": "create",
        "PUT": "update",
        "PATCH": "update",
        "DELETE": "delete",
    }

    def has_permission(self, request, view):
        action = self.action_map.get(request.method)
        resource = getattr(view, "resource_name", None)
        if not action or not resource:
            return True

        if action == "create":
            return user_can_access_owned_resources(request.user, resource, action)

        if getattr(view, "action", None) in {"list", "retrieve"}:
            return user_can_access_owned_resources(request.user, resource, action)

        return True

    def has_object_permission(self, request, view, obj):
        action = self.action_map.get(request.method)
        resource = getattr(view, "resource_name", None)
        return user_has_permission(request.user, resource, action, obj=obj)
