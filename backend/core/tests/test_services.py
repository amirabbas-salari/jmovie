from unittest.mock import patch

from django.test import TestCase, override_settings

from core.models import SupportMessage
from core.services import create_support_message, set_support_message_read_state


class SupportServiceTest(TestCase):
    @override_settings(TELEGRAM_BOT_TOKEN="tok123", TELEGRAM_CHAT_ID="42")
    def test_create_support_message_saves_and_notifies(self):
        with patch("core.utils.notify.requests.post") as mock_post:
            mock_post.return_value.status_code = 200
            msg, delivered = create_support_message(
                data={"category": SupportMessage.CATEGORY_REQUEST, "name": "علی", "message": "درخواست فیلم"},
                ip_address="127.0.0.1",
            )
        self.assertIsNotNone(msg.pk)
        self.assertEqual(delivered, ["telegram"])

    def test_set_read_state_toggles_flag(self):
        msg = SupportMessage.objects.create(message="پیام تست خوانده‌شدن")
        self.assertFalse(msg.is_read)
        set_support_message_read_state(msg, is_read=True)
        msg.refresh_from_db()
        self.assertTrue(msg.is_read)
