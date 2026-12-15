from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.series.api.v1.views import SeriesViewSet

router = DefaultRouter()
router.register("", SeriesViewSet, basename="series")

urlpatterns = [
    path("", include(router.urls)),
]
