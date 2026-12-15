from rest_framework.routers import DefaultRouter

from apps.movies.api.v1.views import MovieViewSet

router = DefaultRouter()
router.register("", MovieViewSet, basename="movie")

urlpatterns = router.urls
