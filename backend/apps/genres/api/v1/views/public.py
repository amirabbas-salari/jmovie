from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from rest_framework import permissions
from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.genres.api.v1.serializers import GenreMinimalSerializer, GenreSerializer
from apps.genres.selectors import get_public_genres_queryset


@method_decorator(cache_page(60 * 5), name="list")
@method_decorator(cache_page(60 * 2), name="retrieve")
class GenreViewSet(ReadOnlyModelViewSet):
    """لیست ژانرها و جزئیات فیلم‌ها/سریال‌های هر ژانر."""

    lookup_field = "slug"
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return get_public_genres_queryset(for_detail=self.action == "retrieve")

    def get_serializer_class(self):
        return GenreMinimalSerializer if self.action == "list" else GenreSerializer
