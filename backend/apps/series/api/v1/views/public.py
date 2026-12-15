from django.core.cache import cache
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema
from rest_framework import permissions, viewsets
from rest_framework.response import Response

from apps.series.api.v1.filters import SeriesFilter
from apps.series.api.v1.serializers import SeriesDetailSerializer, SeriesListSerializer
from apps.series.selectors import get_public_series_queryset
from apps.series.throttles import SeriesAnonThrottle, SeriesThrottle
from core.utils import series_detail_cache_key


class SeriesViewSet(viewsets.ReadOnlyModelViewSet):
    """Series API: لیست و جزئیات سریال‌ها (دارای کش و کنترل VIP)."""

    permission_classes = [permissions.AllowAny]
    throttle_classes = [SeriesThrottle, SeriesAnonThrottle]
    lookup_field = "slug"
    filterset_class = SeriesFilter
    search_fields = ["title", "original_title", "description", "imdb_id"]
    ordering_fields = ["start_date", "imdb_rating", "created_at", "views"]
    ordering = ["-start_date"]

    def get_queryset(self):
        return get_public_series_queryset(for_detail=self.action != "list")

    def get_serializer_class(self):
        return SeriesListSerializer if self.action == "list" else SeriesDetailSerializer

    @extend_schema(
        summary="List series",
        description="Retrieve a list of series with filtering, searching and ordering.",
        parameters=[
            OpenApiParameter("search", OpenApiTypes.STR),
            OpenApiParameter("ordering", OpenApiTypes.STR),
            OpenApiParameter("genre", OpenApiTypes.STR),
            OpenApiParameter("year", OpenApiTypes.INT),
            OpenApiParameter("min_rating", OpenApiTypes.NUMBER),
        ],
        responses={200: SeriesListSerializer(many=True)},
    )
    @method_decorator(cache_page(60 * 2))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        summary="Retrieve series details",
        description=(
            "Retrieve detailed series information including seasons and episodes.\n\n"
            "- Cached for 10 minutes\n"
            "- Download links are visible **only for VIP users**"
        ),
        responses={200: SeriesDetailSerializer},
    )
    def retrieve(self, request, *args, **kwargs):
        slug = self.kwargs.get(self.lookup_field)
        if not request.user.is_authenticated:
            access_tier = "anon"
        elif getattr(request.user, "is_vip", False):
            access_tier = "vip"
        else:
            access_tier = "auth"

        cache_key = series_detail_cache_key(slug, access_tier)
        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data)

        series = self.get_object()
        serializer = self.get_serializer(series, context={"request": request})
        data = serializer.data
        cache.set(cache_key, data, timeout=600)
        return Response(data)
