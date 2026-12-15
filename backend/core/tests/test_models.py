from django.test import TestCase

from core.models import SupportMessage


class SupportMessageModelTest(TestCase):
    def test_str_representation(self):
        msg = SupportMessage.objects.create(
            category=SupportMessage.CATEGORY_REPORT,
            name="کاربر",
            message="لینک خراب است",
        )
        self.assertIn("گزارش لینک خراب", str(msg))
        self.assertIn("کاربر", str(msg))
