from rest_framework import status
from rest_framework.test import APITestCase

from resources.models import Document
from tests_support import bootstrap_access_model


class ResourceAccessTests(APITestCase):
    def setUp(self):
        data = bootstrap_access_model()
        self.admin = data["admin"]
        self.user = data["user"]
        self.second_user = data["second_user"]
        self.own_document = Document.objects.create(owner=self.user, title="My doc", description="")
        self.foreign_document = Document.objects.create(owner=self.second_user, title="Other doc", description="")

    def _login(self, email, password):
        response = self.client.post(
            "/api/auth/login/",
            {"email": email, "password": password},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access_token']}")

    def test_unauthenticated_user_gets_401(self):
        response = self.client.get("/api/documents/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_regular_user_sees_only_owned_documents(self):
        self._login("user@test.com", "User1234!")
        response = self.client.get("/api/documents/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.own_document.id)

    def test_regular_user_cannot_retrieve_foreign_document(self):
        self._login("user@test.com", "User1234!")
        response = self.client.get(f"/api/documents/{self.foreign_document.id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_admin_sees_all_documents(self):
        self._login("admin@test.com", "Admin123!")
        response = self.client.get("/api/documents/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
