from rest_framework import filters, permissions, viewsets
from rest_framework.throttling import ScopedRateThrottle

from apps.downloads.api.v1.permissions import IsVIPUser
from apps.downloads.api.v1.serializers import DownloadSerializer
from apps.downloads.selectors import get_public_downloads_queryset


class DownloadViewSet(viewsets.ReadOnlyModelViewSet):
    """لینک‌های دانلود VIP برای فیلم‌ها و قسمت‌های سریال."""

    serializer_class = DownloadSerializer
    permission_classes = [permissions.IsAuthenticated, IsVIPUser]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "downloads"
    filter_backends = [filters.OrderingFilter]
    ordering = ["quality"]

    def get_queryset(self):
        return get_public_downloads_queryset(
            content_type=self.request.query_params.get("content_type"),
            object_id=self.request.query_params.get("object_id"),
        )
