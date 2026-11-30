from rest_framework.test import APITestCase, APIClient
from rest_framework.authtoken.models import Token

from accounts.models import User


class AuthenticationAPITests(APITestCase):

    def setUp(self):
        self.client = APIClient()

        self.password = "TestPassword2026!"

        self.user = User.objects.create_user(
            username="test_technician",
            password=self.password,
            role=User.Role.TECHNICIAN,
        )

        self.login_url = "/api/auth/login/"
        self.logout_url = "/api/auth/logout/"
        self.me_url = "/api/auth/me/"

    def test_login_with_valid_credentials(self):
        response = self.client.post(
            self.login_url,
            {
                "username": "test_technician",
                "password": self.password,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.data)
        self.assertTrue(
            Token.objects.filter(user=self.user).exists()
        )

    def test_login_with_invalid_password(self):
        response = self.client.post(
            self.login_url,
            {
                "username": "test_technician",
                "password": "WrongPassword2026!",
            },
            format="json",
        )

        self.assertNotEqual(response.status_code, 200)
        self.assertFalse(
            Token.objects.filter(user=self.user).exists()
        )

    def test_login_with_inactive_account(self):
        inactive_user = User.objects.create_user(
            username="inactive_user",
            password=self.password,
            role=User.Role.AUDITOR,
            is_active=False,
        )

        response = self.client.post(
            self.login_url,
            {
                "username": inactive_user.username,
                "password": self.password,
            },
            format="json",
        )

        self.assertNotEqual(response.status_code, 200)
        self.assertFalse(
            Token.objects.filter(user=inactive_user).exists()
        )

    def test_current_user_with_valid_token(self):
        token = Token.objects.create(user=self.user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        response = self.client.get(self.me_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["username"], self.user.username)

    def test_current_user_without_authentication(self):
        response = self.client.get(self.me_url)

        self.assertEqual(response.status_code, 401)

    def test_logout_invalidates_token(self):
        token = Token.objects.create(user=self.user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        logout_response = self.client.post(self.logout_url)

        self.assertEqual(logout_response.status_code, 200)
        self.assertFalse(
            Token.objects.filter(user=self.user).exists()
        )

        # The same token must no longer access protected endpoints.
        me_response = self.client.get(self.me_url)

        self.assertEqual(me_response.status_code, 401)