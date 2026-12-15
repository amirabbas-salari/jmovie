from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from core.api.v1.serializers import SupportMessageCreateSerializer
from core.models import SupportMessage
from core.services import create_support_message
from core.utils import get_client_ip


class SupportMessageCreateView(generics.CreateAPIView):
    """ثبت پیام از صفحه‌ی حمایت/پشتیبانی (عمومی، بدون نیاز به لاگین)."""

    queryset = SupportMessage.objects.all()
    serializer_class = SupportMessageCreateSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "support"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data.get("website"):
            return Response({"ok": True}, status=status.HTTP_201_CREATED)
        msg, delivered = create_support_message(
            data=serializer.validated_data,
            ip_address=get_client_ip(request),
        )
        return Response(
            {"ok": True, "id": msg.id, "delivered_via": delivered},
            status=status.HTTP_201_CREATED,
        )
