from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.adminAPI.api.v1.views.base import AdminModelViewSet
from apps.adminAPI.models import AdminAuditLog
from apps.downloads.api.v1.filters import DownloadFilter
from apps.downloads.api.v1.serializers import AdminDownloadSerializer
from apps.downloads.models import Download
from apps.downloads.selectors import get_admin_downloads_queryset, get_orphan_downloads_queryset
from apps.downloads.services import delete_downloads_by_url, purge_orphan_downloads


class AdminDownloadViewSet(AdminModelViewSet):
    queryset = Download.objects.select_related("content_type").order_by("-created_at")
    serializer_class = AdminDownloadSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = DownloadFilter
    search_fields = ["title", "quality", "language", "url"]
    ordering_fields = ["id", "created_at", "quality"]
    extra_action_permissions = {
        "delete_by_url": "downloads.delete_download",
        "orphans_count": "downloads.view_download",
        "purge_orphans": "downloads.delete_download",
    }

    def get_queryset(self):
        return get_admin_downloads_queryset(
            target_type=self.request.query_params.get("target_type"),
            object_id=self.request.query_params.get("object_id"),
            is_active=self.request.query_params.get("is_active"),
            is_vip=self.request.query_params.get("is_vip"),
            url=(self.request.query_params.get("url") or "").strip(),
        )

    @action(detail=False, methods=["post"], url_path="delete-by-url")
    def delete_by_url(self, request):
        url = (request.data.get("url") or "").strip()
        if not url:
            return Response({"url": "آدرس لینک (url) لازم است."}, status=status.HTTP_400_BAD_REQUEST)
        matches = delete_downloads_by_url(url)
        for instance in matches:
            self._log(request, AdminAuditLog.ACTION_DELETE, instance)
        return Response({"deleted": len(matches), "url": url})

    @action(detail=False, methods=["get"], url_path="orphans-count")
    def orphans_count(self, request):
        return Response({"count": get_orphan_downloads_queryset().count()})

    @action(detail=False, methods=["post"], url_path="purge-orphans")
    def purge_orphans(self, request):
        orphans = purge_orphan_downloads()
        for instance in orphans:
            self._log(request, AdminAuditLog.ACTION_DELETE, instance)
        return Response({"deleted": len(orphans)})
