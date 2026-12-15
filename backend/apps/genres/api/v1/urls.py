from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.genres.api.v1.views import GenreViewSet

router = DefaultRouter()
router.register("", GenreViewSet, basename="genre")

urlpatterns = [
    path("", include(router.urls)),
]
