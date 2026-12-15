from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

User = get_user_model()


class ContentAgentApiAuthTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="regular", email="r@test.ir", password="Str0ng!Pass123")
        self.admin = User.objects.create_superuser(username="su", email="su@test.ir", password="Str0ng!Pass123")

    def test_non_staff_forbidden(self):
        self.client.force_authenticate(self.user)
        res = self.client.get("/api/v1/admin/agent/settings/")
        self.assertEqual(res.status_code, 403)

    def test_superuser_can_read_settings(self):
        self.client.force_authenticate(self.admin)
        res = self.client.get("/api/v1/admin/agent/settings/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("max_items_per_run", res.data)
