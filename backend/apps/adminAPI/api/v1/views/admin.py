from django.conf import settings
from django.core.cache import cache
from django.db import connections
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import filters, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.adminAPI.api.v1.serializers import (
    AdminAuditLogSerializer,
    AdminMeSerializer,
    AdminRoleSerializer,
    PermissionCatalogSerializer,
)
from apps.adminAPI.selectors import (
    get_audit_logs_queryset,
    get_dashboard_stats,
    get_permission_catalog,
    get_roles_queryset,
)
from apps.adminAPI.services import normalize_tmdb_payload
from apps.comments.api.v1.serializers import AdminCommentSerializer
from apps.comments.models import Comment
from apps.movies.api.v1.serializers import AdminMovieListSerializer
from apps.movies.models import Movie
from apps.movies.services import TMDBClient
from apps.series.api.v1.serializers import AdminSeriesListSerializer
from apps.series.models import Series
from core.pagination import AdminPageNumberPagination
from core.permissions import IsStaffMember, IsSuperAdmin

from .base import AuditMixin


class AdminMeView(APIView):
    permission_classes = [IsStaffMember]
    serializer_class = AdminMeSerializer

    def get(self, request):
        return Response(AdminMeSerializer(request.user, context={"request": request}).data)


class AdminPermissionCatalogView(APIView):
    permission_classes = [IsSuperAdmin]

    @extend_schema(responses={200: PermissionCatalogSerializer(many=True)})
    def get(self, request):
        perms = get_permission_catalog()
        return Response(PermissionCatalogSerializer(perms, many=True).data)


class AdminDashboardView(APIView):
    permission_classes = [IsStaffMember]

    @staticmethod
    def _recent_activity():
        try:
            logs = get_audit_logs_queryset()[:8]
            return AdminAuditLogSerializer(logs, many=True).data
        except Exception:
            return []

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        latest_movies = Movie.objects.order_by("-created_at")[:5]
        latest_series = Series.objects.order_by("-created_at")[:5]
        pending_comments = (
            Comment.objects.filter(is_approved=False, is_active=True)
            .select_related("user")
            .order_by("-created_at")[:5]
        )
        data = {
            "stats": get_dashboard_stats(),
            "latest_movies": AdminMovieListSerializer(
                latest_movies, many=True, context={"request": request}
            ).data,
            "latest_series": AdminSeriesListSerializer(
                latest_series, many=True, context={"request": request}
            ).data,
            "pending_comments": AdminCommentSerializer(
                pending_comments, many=True, context={"request": request}
            ).data,
            "recent_activity": self._recent_activity(),
        }
        return Response(data)


class AdminSystemHealthView(APIView):
    permission_classes = [IsStaffMember]

    @extend_schema(responses={200: OpenApiTypes.OBJECT, 503: OpenApiTypes.OBJECT})
    def get(self, request):
        db_ok = True
        try:
            with connections["default"].cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            db_ok = False

        cache_ok = True
        try:
            cache.set("admin:health:ping", "1", 10)
            cache_ok = cache.get("admin:health:ping") == "1"
        except Exception:
            cache_ok = False

        overall = db_ok and cache_ok
        return Response(
            {
                "status": "ok" if overall else "degraded",
                "database": "ok" if db_ok else "error",
                "cache": "ok" if cache_ok else "error",
                "debug": bool(settings.DEBUG),
            },
            status=status.HTTP_200_OK if overall else status.HTTP_503_SERVICE_UNAVAILABLE,
        )


class TmdbLookupView(APIView):
    permission_classes = [IsStaffMember]

    @extend_schema(
        parameters=[
            OpenApiParameter("type", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("by", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("value", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
        ],
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        if not settings.TMDB_API_KEY:
            return Response(
                {"detail": "کلید TMDB_API_KEY در سرور تنظیم نشده است."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        media_type = request.query_params.get("type", "movie")
        by = request.query_params.get("by", "imdb_id")
        value = (request.query_params.get("value") or "").strip()
        if media_type not in ("movie", "series") or by not in ("imdb_id", "tmdb_id") or not value:
            return Response(
                {"detail": "پارامترهای type/by/value معتبر نیستند."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cache_key = f"tmdb-lookup:v2:{media_type}:{by}:{value}"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached)

        client = TMDBClient()
        try:
            if by == "imdb_id":
                tmdb_id = client.find_movie(value) if media_type == "movie" else client.find_tv(value)
                if not tmdb_id:
                    return Response(
                        {"detail": "با این IMDb ID چیزی در TMDB پیدا نشد."},
                        status=status.HTTP_404_NOT_FOUND,
                    )
            else:
                tmdb_id = int(value)
            if media_type == "movie":
                data = client.movie_full_details(tmdb_id)
            else:
                data = client.tv_full_details(tmdb_id)
            try:
                en_data = (
                    client.movie_full_details(tmdb_id, language="en-US")
                    if media_type == "movie"
                    else client.tv_full_details(tmdb_id, language="en-US")
                )
            except Exception:
                en_data = {}
        except (ValueError, TypeError):
            return Response({"detail": "TMDB ID باید عدد باشد."}, status=status.HTTP_400_BAD_REQUEST)
        except Exception:
            return Response(
                {"detail": "ارتباط با TMDB برقرار نشد؛ دوباره تلاش کنید."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        payload = normalize_tmdb_payload(media_type, data, en_data)
        cache.set(cache_key, payload, 60 * 60 * 24)
        return Response(payload)


class AdminRoleViewSet(AuditMixin, viewsets.ModelViewSet):
    permission_classes = [IsSuperAdmin]
    queryset = get_roles_queryset()
    serializer_class = AdminRoleSerializer
    lookup_field = "id"


from django_filters.rest_framework import DjangoFilterBackend

from apps.adminAPI.api.v1.filters import AdminAuditLogFilter


class AdminAuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsSuperAdmin]
    queryset = get_audit_logs_queryset()
    serializer_class = AdminAuditLogSerializer
    pagination_class = AdminPageNumberPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = AdminAuditLogFilter
    search_fields = ["username", "model_label", "object_repr", "action"]
    ordering_fields = ["id", "created_at", "action"]
