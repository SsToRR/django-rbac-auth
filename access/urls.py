from rest_framework.routers import DefaultRouter

from access.views import PermissionViewSet, RoleViewSet, UserAccessViewSet


router = DefaultRouter()
router.register("permissions", PermissionViewSet, basename="permission")
router.register("roles", RoleViewSet, basename="role")
router.register("users", UserAccessViewSet, basename="access-user")

urlpatterns = router.urls
