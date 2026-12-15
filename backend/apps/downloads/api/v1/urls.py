from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.downloads.api.v1.views import DownloadViewSet

router = DefaultRouter()
router.register(r"downloads", DownloadViewSet, basename="download")

urlpatterns = [
    path("", include(router.urls)),
]
