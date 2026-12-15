from django.db import transaction

from core.models import SupportMessage
from core.utils import notify_support_message


def create_support_message(*, data, ip_address=None):
    """ثبت پیام پشتیبانی و ارسال اعلان غیرمسدودکننده به تلگرام/ایمیل."""
    with transaction.atomic():
        msg = SupportMessage.objects.create(
            category=data.get("category", SupportMessage.CATEGORY_GENERAL),
            name=data.get("name", ""),
            email=data.get("email", ""),
            subject=data.get("subject", ""),
            message=data["message"],
            meta=data.get("meta", {}),
            ip_address=ip_address,
        )
    delivered = notify_support_message(msg)
    return msg, delivered


def set_support_message_read_state(msg: SupportMessage, *, is_read: bool) -> SupportMessage:
    if msg.is_read != is_read:
        msg.is_read = is_read
        msg.save(update_fields=["is_read", "updated_at"])
    return msg
