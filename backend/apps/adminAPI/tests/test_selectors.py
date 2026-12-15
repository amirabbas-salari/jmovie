from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.adminAPI.selectors import get_dashboard_stats, get_permission_catalog
from core.models import SupportMessage

User = get_user_model()


class AdminSelectorTest(TestCase):
    def test_dashboard_stats_includes_support_and_requests(self):
        SupportMessage.objects.create(message="Broken link")
        stats = get_dashboard_stats()
        self.assertEqual(stats["support_pending"], 1)
        self.assertIn("movie_requests_pending", stats)
        self.assertGreater(get_permission_catalog().count(), 0)
