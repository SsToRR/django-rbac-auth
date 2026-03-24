from rest_framework import permissions, viewsets

from access.permissions import ResourcePermission
from access.services import user_has_permission
from resources.models import Document, Project
from resources.serializers import DocumentSerializer, ProjectSerializer


class OwnedResourceViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, ResourcePermission]

    def get_queryset(self):
        queryset = super().get_queryset()
        if user_has_permission(self.request.user, self.resource_name, "read"):
            return queryset
        return queryset.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class DocumentViewSet(OwnedResourceViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    resource_name = "document"


class ProjectViewSet(OwnedResourceViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    resource_name = "project"
