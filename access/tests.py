from rest_framework import status
from rest_framework.test import APITestCase

from access.models import Permission, PermissionScope
from tests_support import bootstrap_access_model


class AccessManagementTests(APITestCase):
    def setUp(self):
        data = bootstrap_access_model()
        self.admin = data["admin"]
        self.user = data["user"]
        self.permission = Permission.objects.create(
            resource="permission",
            action="read",
            scope=PermissionScope.GLOBAL,
        )

    def _login(self, email, password):
        response = self.client.post(
            "/api/auth/login/",
            {"email": email, "password": password},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access_token']}")

    def test_admin_endpoints_require_authentication(self):
        response = self.client.get("/api/access/permissions/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_regular_user_gets_403_for_admin_endpoints(self):
        self._login("user@test.com", "User1234!")
        response = self.client.get("/api/access/permissions/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_list_permissions(self):
        self._login("admin@test.com", "Admin123!")
        response = self.client.get("/api/access/permissions/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
