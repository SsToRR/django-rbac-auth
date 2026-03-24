from rest_framework.routers import DefaultRouter

from resources.views import DocumentViewSet, ProjectViewSet


router = DefaultRouter()
router.register("documents", DocumentViewSet, basename="document")
router.register("projects", ProjectViewSet, basename="project")

urlpatterns = router.urls
