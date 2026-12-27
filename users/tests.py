from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class UserAPITests(APITestCase):
    def test_register_creates_user(self):
        res = self.client.post(
            "/api/users/register/", {"email": "new@ex.com", "password": "Secret123!"}
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="new@ex.com").exists())
        self.assertNotIn("password", res.data)  # пароль наружу не утекает

    def test_register_duplicate_email(self):
        User.objects.create_user(email="dup@ex.com", password="Secret123!")
        res = self.client.post(
            "/api/users/register/", {"email": "dup@ex.com", "password": "Secret123!"}
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_requires_fields(self):
        self.assertEqual(
            self.client.post("/api/users/register/", {}).status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_login_returns_tokens(self):
        User.objects.create_user(email="log@ex.com", password="Secret123!")
        res = self.client.post(
            "/api/users/login/", {"email": "log@ex.com", "password": "Secret123!"}
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    def test_login_wrong_password(self):
        User.objects.create_user(email="bad@ex.com", password="Secret123!")
        self.assertEqual(
            self.client.post(
                "/api/users/login/", {"email": "bad@ex.com", "password": "wrong"}
            ).status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_current_user_requires_auth(self):
        self.assertEqual(
            self.client.get("/api/users/current/").status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_current_user_returns_self(self):
        user = User.objects.create_user(email="me@ex.com", password="Secret123!")
        self.client.force_authenticate(user=user)
        res = self.client.get("/api/users/current/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["email"], "me@ex.com")
