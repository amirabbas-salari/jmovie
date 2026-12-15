from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.movies.api.v1.serializers import MovieListSerializer
from apps.people.api.v1.serializers import PersonListSerializer
from apps.search.selectors import global_search, search_movies, search_series
from apps.series.api.v1.serializers import SeriesListSerializer


@method_decorator(cache_page(60), name="get")
@extend_schema(
    tags=["Search"],
    summary="Global search across movies, series, and people",
    parameters=[OpenApiParameter("q", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False)],
    responses={200: OpenApiTypes.OBJECT},
)
class GlobalSearchView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        if not q:
            return Response({"movies": [], "series": [], "people": []})
        results = global_search(q)
        return Response(
            {
                "movies": MovieListSerializer(results["movies"], many=True, context={"request": request}).data,
                "series": SeriesListSerializer(results["series"], many=True, context={"request": request}).data,
                "people": PersonListSerializer(results["people"], many=True, context={"request": request}).data,
            }
        )


@method_decorator(cache_page(60), name="get")
@extend_schema(
    tags=["Search"],
    summary="Search movies",
    parameters=[OpenApiParameter("q", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False)],
    responses={200: MovieListSerializer(many=True)},
)
class MovieSearchView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        if not q:
            return Response([])
        movies = search_movies(q)
        return Response(MovieListSerializer(movies, many=True, context={"request": request}).data)


@method_decorator(cache_page(60), name="get")
@extend_schema(
    tags=["Search"],
    summary="Search series",
    parameters=[OpenApiParameter("q", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False)],
    responses={200: SeriesListSerializer(many=True)},
)
class SeriesSearchView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        if not q:
            return Response([])
        series = search_series(q)
        return Response(SeriesListSerializer(series, many=True, context={"request": request}).data)
