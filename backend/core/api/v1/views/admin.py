from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.api.v1.serializers import AdminSupportMessageSerializer
from core.models import SupportMessage
from core.pagination import AdminResultsSetPagination
from core.permissions import HasModelPermission
from core.selectors import get_support_messages_queryset
from core.services import set_support_message_read_state


class AdminSupportMessageViewSet(viewsets.ModelViewSet):
    """مدیریت پیام‌های پشتیبانی/گزارش لینک خراب در پنل ادمین."""

    queryset = SupportMessage.objects.all()
    serializer_class = AdminSupportMessageSerializer
    permission_classes = [HasModelPermission]
    pagination_class = AdminResultsSetPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "email", "subject", "message"]
    ordering_fields = ["id", "created_at", "is_read", "category"]
    lookup_field = "id"
    extra_action_permissions = {
        "mark_read": "core.change_supportmessage",
        "mark_unread": "core.change_supportmessage",
    }

    def get_queryset(self):
        category = self.request.query_params.get("category")
        is_read_param = self.request.query_params.get("is_read")
        is_read = None
        if is_read_param in ("true", "false"):
            is_read = is_read_param == "true"
        return get_support_messages_queryset(category=category, is_read=is_read)

    @action(detail=True, methods=["post"], url_path="mark-read")
    def mark_read(self, request, id=None):
        msg = set_support_message_read_state(self.get_object(), is_read=True)
        return Response(self.get_serializer(msg).data)

    @action(detail=True, methods=["post"], url_path="mark-unread")
    def mark_unread(self, request, id=None):
        msg = set_support_message_read_state(self.get_object(), is_read=False)
        return Response(self.get_serializer(msg).data)
