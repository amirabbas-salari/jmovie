from rest_framework.decorators import action
from rest_framework.response import Response

from apps.adminAPI.api.v1.views.base import (
    AdminModelViewSet,
    MediaBulkActionsMixin,
    MediaImportExportMixin,
)
from apps.adminAPI.models import AdminAuditLog
from apps.movies.api.v1.serializers import AdminMovieListSerializer, AdminMovieSerializer
from apps.movies.models import Movie
from apps.movies.selectors import get_admin_movies_queryset
from apps.movies.services import toggle_movie_active


class AdminMovieViewSet(MediaImportExportMixin, MediaBulkActionsMixin, AdminModelViewSet):
    extra_action_permissions = {
        "bulk_delete": "movies.delete_movie",
        "purge_without_downloads": "movies.delete_movie",
        "without_downloads_count": "movies.view_movie",
        "without_downloads": "movies.view_movie",
        "export_json": "movies.view_movie",
        "import_json": "movies.add_movie",
        "toggle_active": "movies.change_movie",
    }
    queryset = Movie.objects.all().order_by("-updated_at")
    serializer_class = AdminMovieSerializer
    list_serializer_class = AdminMovieListSerializer
    search_fields = ["title", "original_title", "imdb_id", "tmdb_id"]
    ordering_fields = ["id", "release_date", "imdb_rating", "views", "created_at", "updated_at"]

    def get_queryset(self):
        return get_admin_movies_queryset(
            action=self.action,
            is_active=self.request.query_params.get("is_active"),
        )

    @action(detail=True, methods=["post"], url_path="toggle-active")
    def toggle_active(self, request, id=None):
        movie = toggle_movie_active(self.get_object())
        self._log(request, AdminAuditLog.ACTION_UPDATE, movie)
        return Response(self.get_serializer(movie).data)
