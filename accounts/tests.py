from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import AuthSession, User
from tests_support import bootstrap_access_model


class AuthenticationFlowTests(APITestCase):
    def test_register_login_logout_flow(self):
        register_response = self.client.post(
            "/api/auth/register/",
            {
                "first_name": "Ivan",
                "last_name": "Petrov",
                "middle_name": "Ivanovich",
                "email": "ivan@example.com",
                "password": "Passw0rd!",
                "confirm_password": "Passw0rd!",
            },
            format="json",
        )
        self.assertEqual(register_response.status_code, status.HTTP_201_CREATED)

        login_response = self.client.post(
            "/api/auth/login/",
            {"email": "ivan@example.com", "password": "Passw0rd!"},
            format="json",
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        token = login_response.data["access_token"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        profile_response = self.client.get("/api/auth/profile/")
        self.assertEqual(profile_response.status_code, status.HTTP_200_OK)

        logout_response = self.client.post("/api/auth/logout/")
        self.assertEqual(logout_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(AuthSession.objects.get(user__email="ivan@example.com").is_active)

        after_logout = self.client.get("/api/auth/profile/")
        self.assertEqual(after_logout.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_soft_delete_blocks_future_login(self):
        user = User.objects.create(
            email="delete-me@example.com",
            first_name="Delete",
            last_name="Me",
            middle_name="",
            password_hash="",
        )
        user.set_password("Passw0rd!")
        user.save(update_fields=["password_hash"])

        login_response = self.client.post(
            "/api/auth/login/",
            {"email": "delete-me@example.com", "password": "Passw0rd!"},
            format="json",
        )
        token = login_response.data["access_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        delete_response = self.client.delete("/api/auth/profile/")
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)

        relogin_response = self.client.post(
            "/api/auth/login/",
            {"email": "delete-me@example.com", "password": "Passw0rd!"},
            format="json",
        )
        self.assertEqual(relogin_response.status_code, status.HTTP_400_BAD_REQUEST)


class ProfileSecurityTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create(
            email="profile@example.com",
            first_name="Profile",
            last_name="Owner",
            middle_name="",
            password_hash="",
        )
        self.user.set_password("Passw0rd!")
        self.user.save(update_fields=["password_hash"])
        login_response = self.client.post(
            "/api/auth/login/",
            {"email": "profile@example.com", "password": "Passw0rd!"},
            format="json",
        )
        self.token = login_response.data["access_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.token}")

    def test_password_change_invalidates_current_session(self):
        response = self.client.patch(
            "/api/auth/profile/",
            {"password": "NewPassw0rd!"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        current_profile = self.client.get("/api/auth/profile/")
        self.assertEqual(current_profile.status_code, status.HTTP_401_UNAUTHORIZED)
