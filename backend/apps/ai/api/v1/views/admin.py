from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from apps.adminAPI.api.v1.views.base import AdminModelViewSet
from apps.ai.api.v1.filters import MovieRequestFilter
from apps.ai.api.v1.serializers import AdminMovieRequestSerializer
from apps.ai.selectors import get_movie_requests_queryset


class AdminMovieRequestViewSet(AdminModelViewSet):
    queryset = get_movie_requests_queryset()
    serializer_class = AdminMovieRequestSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = MovieRequestFilter
    search_fields = ["title", "imdb_id", "requested_by__username"]
    ordering_fields = ["id", "created_at", "status", "year"]

    def get_queryset(self):
        return get_movie_requests_queryset(
            status=self.request.query_params.get("status"),
            media_type=self.request.query_params.get("media_type"),
        )
