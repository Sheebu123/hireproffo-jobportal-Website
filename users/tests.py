from django.contrib.auth.models import User
from django.test import TestCase
from users.models import UserProfile


class UserAuthTests(TestCase):
    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(
            "/users/register/",
            {
                "first_name": "Test",
                "last_name": "User",
                "email": "test@example.com",
                "password": "StrongPass123!",
                "role": UserProfile.ROLE_CANDIDATE,
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username="test@example.com").exists())
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_and_logout(self):
        User.objects.create_user(username="a@a.com", email="a@a.com", password="pass12345")
        login_response = self.client.post(
            "/users/login/",
            {"email": "a@a.com", "password": "pass12345"},
            follow=True,
        )
        self.assertEqual(login_response.status_code, 200)
        self.assertTrue(login_response.wsgi_request.user.is_authenticated)

        logout_response = self.client.post("/users/logout/", follow=True)
        self.assertEqual(logout_response.status_code, 200)
        self.assertFalse(logout_response.wsgi_request.user.is_authenticated)
