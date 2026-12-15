from collections import defaultdict

from django.contrib.auth import get_user_model
from django.db.models import prefetch_related_objects

from apps.accounts.models import MovieUserStatus, SeriesUserStatus

User = get_user_model()

LIST_STATUS_MAP = {
    "favorite": MovieUserStatus.STATUS_FAVORITE,
    "watchlist": MovieUserStatus.STATUS_WATCH_LATER,
    "watched": MovieUserStatus.STATUS_WATCHED,
}

_STATUS_TO_LIST = {status: name for name, status in LIST_STATUS_MAP.items()}


def get_my_lists_data(user):
    movie_rows = list(
        MovieUserStatus.objects.filter(user=user)
        .select_related("movie")
        .order_by("-created_at")
    )
    series_rows = list(
        SeriesUserStatus.objects.filter(user=user)
        .select_related("series")
        .order_by("-created_at")
    )

    if movie_rows:
        prefetch_related_objects([row.movie for row in movie_rows], "genres")
    if series_rows:
        prefetch_related_objects([row.series for row in series_rows], "genres")

    result = {list_name: [] for list_name in LIST_STATUS_MAP}
    for row in movie_rows:
        list_name = _STATUS_TO_LIST.get(row.status)
        if list_name:
            result[list_name].append(
                {
                    "media_type": "movie",
                    "added_at": row.created_at,
                    "media": row.movie,
                }
            )
    for row in series_rows:
        list_name = _STATUS_TO_LIST.get(row.status)
        if list_name:
            result[list_name].append(
                {
                    "media_type": "series",
                    "added_at": row.created_at,
                    "media": row.series,
                }
            )

    for entries in result.values():
        entries.sort(key=lambda item: item["added_at"], reverse=True)
    return result


def get_my_list_ids(user):
    movie_ids_by_status = defaultdict(list)
    for status_val, movie_id in MovieUserStatus.objects.filter(user=user).values_list(
        "status", "movie_id"
    ):
        movie_ids_by_status[status_val].append(movie_id)

    series_ids_by_status = defaultdict(list)
    for status_val, series_id in SeriesUserStatus.objects.filter(user=user).values_list(
        "status", "series_id"
    ):
        series_ids_by_status[status_val].append(series_id)

    return {
        list_name: {
            "movie": movie_ids_by_status[status_value],
            "series": series_ids_by_status[status_value],
        }
        for list_name, status_value in LIST_STATUS_MAP.items()
    }


def get_admin_users_queryset(*, role=None, is_active=None):
    qs = User.objects.prefetch_related("groups", "user_permissions").order_by("-date_joined")
    if role == "staff":
        qs = qs.filter(is_staff=True, is_superuser=False)
    elif role == "superuser":
        qs = qs.filter(is_superuser=True)
    elif role == "vip":
        qs = qs.filter(is_vip=True)
    elif role == "user":
        qs = qs.filter(is_staff=False, is_superuser=False)
    if is_active in ("true", "false"):
        qs = qs.filter(is_active=is_active == "true")
    return qs
