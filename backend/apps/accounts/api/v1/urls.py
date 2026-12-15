from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.accounts.api.v1.views import (
    EpisodeWatchStatusViewSet,
    LogoutView,
    MovieUserStatusViewSet,
    MyListIdsView,
    MyListsView,
    MyListToggleView,
    SeriesUserStatusViewSet,
    UserListItemViewSet,
    UserListViewSet,
    UserProfileView,
    UserRegisterView,
)

router = DefaultRouter()
router.register(r"lists", UserListViewSet, basename="user-lists")
router.register(r"list-items", UserListItemViewSet, basename="user-list-items")
router.register(r"movie-statuses", MovieUserStatusViewSet, basename="movie-user-statuses")
router.register(r"series-statuses", SeriesUserStatusViewSet, basename="series-user-statuses")
router.register(r"episode-statuses", EpisodeWatchStatusViewSet, basename="episode-watch-statuses")

urlpatterns = [
    path("register/", UserRegisterView.as_view(), name="user-register"),
    path("logout/", LogoutView.as_view(), name="user-logout"),
    path("profile/", UserProfileView.as_view(), name="user-profile"),
    path("my-lists/", MyListsView.as_view(), name="my-lists"),
    path("my-lists/ids/", MyListIdsView.as_view(), name="my-lists-ids"),
    path("my-lists/toggle/", MyListToggleView.as_view(), name="my-lists-toggle"),
    path(
        "lists/<int:list_pk>/items/",
        UserListItemViewSet.as_view({"get": "list", "post": "create"}),
        name="user-list-nested-items",
    ),
    path(
        "lists/<int:list_pk>/items/<int:pk>/",
        UserListItemViewSet.as_view(
            {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
        ),
        name="user-list-nested-item-detail",
    ),
    path("", include(router.urls)),
]
