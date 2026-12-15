from core.models import SupportMessage


def get_support_messages_queryset(*, category=None, is_read=None):
    qs = SupportMessage.objects.all().order_by("-created_at")
    if category in (
        SupportMessage.CATEGORY_GENERAL,
        SupportMessage.CATEGORY_REPORT,
        SupportMessage.CATEGORY_REQUEST,
    ):
        qs = qs.filter(category=category)
    if is_read is not None:
        qs = qs.filter(is_read=bool(is_read))
    return qs


def count_unread_support_messages():
    return SupportMessage.objects.filter(is_read=False).count()
