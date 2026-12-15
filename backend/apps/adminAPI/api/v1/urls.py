from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.accounts.api.v1.views import AdminUserViewSet
from apps.adminAPI.api.v1.views import (
    AdminAuditLogViewSet,
    AdminDashboardView,
    AdminMeView,
    AdminPermissionCatalogView,
    AdminRoleViewSet,
    AdminSystemHealthView,
    TmdbLookupView,
)
from apps.ai.api.v1.views import AdminMovieRequestViewSet
from apps.collection.api.v1.views import AdminCollectionItemViewSet, AdminCollectionViewSet
from apps.comments.api.v1.views import AdminCommentViewSet
from apps.downloads.api.v1.views import AdminDownloadViewSet
from apps.genres.api.v1.views import AdminGenreViewSet
from apps.movies.api.v1.views import AdminMovieViewSet
from apps.people.api.v1.views import AdminPersonViewSet
from apps.series.api.v1.views import (
    AdminEpisodeViewSet,
    AdminSeasonViewSet,
    AdminSeriesViewSet,
)
from core.api.v1.views import AdminSupportMessageViewSet

router = DefaultRouter()
router.register("movies", AdminMovieViewSet, basename="admin-movies")
router.register("series", AdminSeriesViewSet, basename="admin-series")
router.register("seasons", AdminSeasonViewSet, basename="admin-seasons")
router.register("episodes", AdminEpisodeViewSet, basename="admin-episodes")
router.register("people", AdminPersonViewSet, basename="admin-people")
router.register("genres", AdminGenreViewSet, basename="admin-genres")
router.register("collections", AdminCollectionViewSet, basename="admin-collections")
router.register("collection-items", AdminCollectionItemViewSet, basename="admin-collection-items")
router.register("downloads", AdminDownloadViewSet, basename="admin-downloads")
router.register("comments", AdminCommentViewSet, basename="admin-comments")
router.register("users", AdminUserViewSet, basename="admin-users")
router.register("roles", AdminRoleViewSet, basename="admin-roles")
router.register("audit-logs", AdminAuditLogViewSet, basename="admin-audit-logs")
router.register("support", AdminSupportMessageViewSet, basename="admin-support")
router.register("movie-requests", AdminMovieRequestViewSet, basename="admin-movie-requests")

urlpatterns = [
    path("me/", AdminMeView.as_view(), name="admin-me"),
    path("dashboard/", AdminDashboardView.as_view(), name="admin-dashboard"),
    path("permissions/", AdminPermissionCatalogView.as_view(), name="admin-permissions"),
    path("tmdb/lookup/", TmdbLookupView.as_view(), name="admin-tmdb-lookup"),
    path("system/health/", AdminSystemHealthView.as_view(), name="admin-system-health"),
] + router.urls
