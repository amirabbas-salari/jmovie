from django.core.cache import cache
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema
from rest_framework import permissions, viewsets
from rest_framework.response import Response

from apps.movies.api.v1.filters import MovieFilter
from apps.movies.api.v1.serializers import MovieDetailSerializer, MovieListSerializer
from apps.movies.selectors import get_public_movies_queryset
from apps.movies.throttles import MovieAnonThrottle, MovieThrottle
from core.utils import movie_detail_cache_key


class MovieViewSet(viewsets.ReadOnlyModelViewSet):
    """Movie API: لیست و جزئیات فیلم‌ها (دارای کش و کنترل دسترسی VIP)."""

    permission_classes = [permissions.AllowAny]
    throttle_classes = [MovieThrottle, MovieAnonThrottle]
    lookup_field = "slug"
    filterset_class = MovieFilter
    search_fields = ["title", "original_title", "imdb_id"]
    ordering_fields = ["release_date", "imdb_rating", "created_at", "views"]
    ordering = ["-release_date"]

    def get_queryset(self):
        return get_public_movies_queryset(for_detail=self.action != "list")

    def get_serializer_class(self):
        return MovieListSerializer if self.action == "list" else MovieDetailSerializer

    @extend_schema(
        summary="List movies",
        description="Retrieve a list of movies with filtering, searching and ordering.",
        parameters=[
            OpenApiParameter("search", OpenApiTypes.STR),
            OpenApiParameter("ordering", OpenApiTypes.STR),
            OpenApiParameter("genre", OpenApiTypes.STR),
            OpenApiParameter("year", OpenApiTypes.INT),
            OpenApiParameter("min_rating", OpenApiTypes.NUMBER),
        ],
        responses={200: MovieListSerializer(many=True)},
    )
    @method_decorator(cache_page(60 * 2))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        summary="Retrieve movie details",
        description=(
            "Retrieve detailed movie information.\n\n"
            "- Cached for 10 minutes\n"
            "- Download links are visible **only for VIP users**"
        ),
        responses={200: MovieDetailSerializer},
    )
    def retrieve(self, request, *args, **kwargs):
        slug = self.kwargs.get(self.lookup_field)
        if not request.user.is_authenticated:
            access_tier = "anon"
        elif getattr(request.user, "is_vip", False):
            access_tier = "vip"
        else:
            access_tier = "auth"

        cache_key = movie_detail_cache_key(slug, access_tier)
        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data)

        movie = self.get_object()
        serializer = self.get_serializer(movie, context={"request": request})
        data = serializer.data
        cache.set(cache_key, data, timeout=600)
        return Response(data)
