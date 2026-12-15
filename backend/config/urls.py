from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)
from rest_framework.permissions import IsAdminUser
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.api.v1.views import (
    LogoutView,
    ThrottledTokenObtainPairView,
    UserProfileView,
    UserRegisterView,
)
from config.seo_views import robots_view, sitemap_view
from core.api.v1.views import HealthCheckView

api_v1_patterns = [
    # Health
    path("health/", HealthCheckView.as_view(), name="v1-health"),

    # Auth & current user identity
    path("auth/register/", UserRegisterView.as_view(), name="v1-auth-register"),
    path("auth/token/", ThrottledTokenObtainPairView.as_view(), name="v1-token-obtain"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="v1-token-refresh"),
    path("auth/logout/", LogoutView.as_view(), name="v1-auth-logout"),
    path("auth/me/", UserProfileView.as_view(), name="v1-auth-me"),

    # User resources (lists & watch statuses)
    path("accounts/", include("apps.accounts.api.v1.urls")),

    # Public catalog & services
    path("search/", include("apps.search.api.v1.urls")),
    path("movies/", include("apps.movies.api.v1.urls")),
    path("series/", include("apps.series.api.v1.urls")),
    path("genres/", include("apps.genres.api.v1.urls")),
    path("comments/", include("apps.comments.api.v1.urls")),
    path("people/", include("apps.people.api.v1.urls")),
    path("collections/", include("apps.collection.api.v1.urls")),
    path("ai/", include("apps.ai.api.v1.urls")),
    path("support/", include("core.api.v1.urls")),

    # Admin API & content agent
    path("admin/", include("apps.adminAPI.api.v1.urls")),
    path("admin/agent/", include("apps.content_agent.api.v1.urls")),

    # OpenAPI schema & documentation (Admin-only)
    path(
        "schema/",
        SpectacularAPIView.as_view(permission_classes=[IsAdminUser]),
        name="schema",
    ),
    path(
        "docs/",
        SpectacularSwaggerView.as_view(url_name="schema", permission_classes=[IsAdminUser]),
        name="swagger-ui",
    ),
    path(
        "redoc/",
        SpectacularRedocView.as_view(url_name="schema", permission_classes=[IsAdminUser]),
        name="redoc",
    ),
]

urlpatterns = [
    # SEO
    path("sitemap.xml", sitemap_view, name="sitemap"),
    path("robots.txt", robots_view, name="robots"),

    # Infrastructure health probe
    path("health/", HealthCheckView.as_view(), name="health"),

    # Django built-in admin
    path("django-admin/", admin.site.urls),

    # Canonical Versioned API v1
    path("api/v1/", include(api_v1_patterns)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
