from django.test import TestCase

from core.models import SupportMessage
from core.selectors import count_unread_support_messages, get_support_messages_queryset


class SupportSelectorTest(TestCase):
    def setUp(self):
        SupportMessage.objects.create(category=SupportMessage.CATEGORY_GENERAL, message="پیام اول", is_read=False)
        SupportMessage.objects.create(category=SupportMessage.CATEGORY_REPORT, message="گزارش دوم", is_read=True)

    def test_count_unread_and_filter_by_category(self):
        self.assertEqual(count_unread_support_messages(), 1)
        reports = get_support_messages_queryset(category=SupportMessage.CATEGORY_REPORT)
        self.assertEqual(reports.count(), 1)
        unread = get_support_messages_queryset(is_read=False)
        self.assertEqual(unread.count(), 1)
