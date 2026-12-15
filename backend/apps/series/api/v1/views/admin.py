from rest_framework.decorators import action
from rest_framework.response import Response

from apps.adminAPI.api.v1.views.base import (
    AdminModelViewSet,
    MediaBulkActionsMixin,
    MediaImportExportMixin,
)
from apps.adminAPI.models import AdminAuditLog
from apps.series.api.v1.serializers import (
    AdminEpisodeSerializer,
    AdminSeasonSerializer,
    AdminSeriesListSerializer,
    AdminSeriesSerializer,
)
from apps.series.models import Episode, Season, Series
from apps.series.selectors import (
    get_admin_episodes_queryset,
    get_admin_seasons_queryset,
    get_admin_series_queryset,
)
from apps.series.services import toggle_series_active


class AdminSeriesViewSet(MediaImportExportMixin, MediaBulkActionsMixin, AdminModelViewSet):
    media_is_series = True
    extra_action_permissions = {
        "bulk_delete": "series.delete_series",
        "purge_without_downloads": "series.delete_series",
        "without_downloads_count": "series.view_series",
        "without_downloads": "series.view_series",
        "export_json": "series.view_series",
        "import_json": "series.add_series",
        "toggle_active": "series.change_series",
    }
    queryset = Series.objects.all().order_by("-updated_at")
    serializer_class = AdminSeriesSerializer
    list_serializer_class = AdminSeriesListSerializer
    search_fields = ["title", "original_title", "imdb_id", "tmdb_id"]
    ordering_fields = ["id", "start_date", "imdb_rating", "views", "created_at", "updated_at"]

    def get_queryset(self):
        return get_admin_series_queryset(
            action=self.action,
            is_ended=self.request.query_params.get("is_ended"),
        )

    @action(detail=True, methods=["post"], url_path="toggle-active")
    def toggle_active(self, request, id=None):
        series = toggle_series_active(self.get_object())
        self._log(request, AdminAuditLog.ACTION_UPDATE, series)
        return Response(self.get_serializer(series).data)


class AdminSeasonViewSet(AdminModelViewSet):
    queryset = Season.objects.select_related("series").order_by("season_number")
    serializer_class = AdminSeasonSerializer
    search_fields = ["title", "series__title"]
    ordering_fields = ["id", "season_number", "release_date", "created_at"]

    def get_queryset(self):
        return get_admin_seasons_queryset(series_id=self.request.query_params.get("series"))


class AdminEpisodeViewSet(AdminModelViewSet):
    queryset = Episode.objects.select_related("season", "season__series").order_by("episode_number")
    serializer_class = AdminEpisodeSerializer
    search_fields = ["title", "season__series__title"]
    ordering_fields = ["id", "episode_number", "air_date", "vote_average", "created_at"]

    def get_queryset(self):
        return get_admin_episodes_queryset(
            action=self.action,
            season_id=self.request.query_params.get("season"),
            series_id=self.request.query_params.get("series"),
        )
