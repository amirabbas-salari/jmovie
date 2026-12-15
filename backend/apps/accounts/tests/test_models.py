from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class UserModelTest(TestCase):
    def test_email_normalized_to_lowercase_on_save(self):
        u = User.objects.create_user(
            username="normuser",
            email="TestUser@Example.COM",
            password="Str0ng!Pass123",
        )
        self.assertEqual(u.email, "testuser@example.com")
