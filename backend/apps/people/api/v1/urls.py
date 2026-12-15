from rest_framework.routers import DefaultRouter

from apps.people.api.v1.views import PersonViewSet

router = DefaultRouter()
router.register("", PersonViewSet, basename="people")

urlpatterns = router.urls
