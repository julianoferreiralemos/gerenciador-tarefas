from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


class AuthenticationAPITests(APITestCase):
    def test_register_login_refresh_and_read_profile(self):
        credentials = {"username": "juliano-test", "password": "test-password-2026"}
        registered = self.client.post(
            reverse("register"),
            {**credentials, "email": "juliano@example.com"},
            format="json",
        )
        self.assertEqual(registered.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", registered.data)
        self.assertTrue(
            get_user_model().objects.get(username=credentials["username"]).check_password(
                credentials["password"]
            )
        )

        login = self.client.post(reverse("token_obtain_pair"), credentials, format="json")
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        self.assertIn("access", login.data)
        self.assertIn("refresh", login.data)

        refresh = self.client.post(
            reverse("token_refresh"), {"refresh": login.data["refresh"]}, format="json"
        )
        self.assertEqual(refresh.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.data['access']}")
        profile = self.client.get(reverse("me"))
        self.assertEqual(profile.status_code, status.HTTP_200_OK)
        self.assertEqual(profile.data["username"], credentials["username"])
        self.assertNotIn("password", profile.data)
