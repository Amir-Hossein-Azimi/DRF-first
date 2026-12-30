from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Profile

User = get_user_model()


class AccountAPITests(APITestCase):
    def setUp(self):
        self.register_url = reverse("register")
        self.login_url = reverse("login")
        self.refresh_url = reverse("token-refresh")
        self.profile_url = reverse("profile")
        self.user_data = {
            "username": "amir",
            "email": "amir@example.com",
            "first_name": "Amir",
            "last_name": "Azimi",
            "password": "StrongPass123!",
        }

    def register_user(self):
        return self.client.post(self.register_url, self.user_data, format="json")

    def login_user(self):
        return self.client.post(
            self.login_url,
            {"username": "amir", "password": "StrongPass123!"},
            format="json",
        )

    def authenticate(self):
        response = self.login_user()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        return response

    def test_api_root_is_available(self):
        response = self.client.get(reverse("api-root"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["endpoints"]["profile"], "/api/profile/")

    def test_register_creates_user_and_profile(self):
        response = self.register_user()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)
        user = User.objects.get(username="amir")
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_register_rejects_duplicate_email(self):
        self.register_user()
        data = {**self.user_data, "username": "another"}

        response = self.client.post(self.register_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_register_rejects_weak_password(self):
        data = {**self.user_data, "password": "123"}

        response = self.client.post(self.register_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_login_returns_access_and_refresh_tokens(self):
        self.register_user()

        response = self.login_user()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_rejects_wrong_password(self):
        self.register_user()

        response = self.client.post(
            self.login_url,
            {"username": "amir", "password": "wrong-password"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_returns_new_access_token(self):
        self.register_user()
        login_response = self.login_user()

        response = self.client.post(
            self.refresh_url,
            {"refresh": login_response.data["refresh"]},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    def test_profile_requires_authentication(self):
        response = self.client.get(self.profile_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_get_and_update_own_profile(self):
        self.register_user()
        self.authenticate()

        get_response = self.client.get(self.profile_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)
        self.assertEqual(get_response.data["username"], "amir")
        self.assertEqual(get_response.data["email"], "amir@example.com")

        patch_response = self.client.patch(
            self.profile_url,
            {
                "first_name": "AmirHossein",
                "phone": "09123456789",
                "bio": "Backend student",
            },
            format="json",
        )

        self.assertEqual(patch_response.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_response.data["first_name"], "AmirHossein")
        self.assertEqual(patch_response.data["phone"], "09123456789")
        self.assertEqual(patch_response.data["bio"], "Backend student")

    def test_profile_is_created_for_existing_user_without_profile(self):
        user = User.objects.create_user(
            username="olduser",
            email="old@example.com",
            password="StrongPass123!",
        )
        self.client.force_authenticate(user=user)

        response = self.client.get(self.profile_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(Profile.objects.filter(user=user).exists())
