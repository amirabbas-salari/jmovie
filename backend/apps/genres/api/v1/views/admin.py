from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from apps.adminAPI.api.v1.views.base import AdminModelViewSet
from apps.genres.api.v1.filters import GenreFilter
from apps.genres.api.v1.serializers import AdminGenreSerializer
from apps.genres.models import Genre
from apps.genres.selectors import get_admin_genres_queryset


class AdminGenreViewSet(AdminModelViewSet):
    queryset = Genre.objects.all().order_by("name")
    serializer_class = AdminGenreSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = GenreFilter
    search_fields = ["name", "slug"]
    ordering_fields = ["id", "name", "created_at"]

    def get_queryset(self):
        return get_admin_genres_queryset()
