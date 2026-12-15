from django.contrib.contenttypes.models import ContentType
from django.db.models import Count, Exists, OuterRef, Prefetch

from apps.downloads.models import Download
from apps.series.models import Episode, Season, Series, SeriesCast


def get_public_series_queryset(*, for_detail=False):
    qs = Series.objects.filter(is_active=True).prefetch_related("genres")
    if not for_detail:
        return qs.only(
            "id",
            "title",
            "original_title",
            "slug",
            "poster_url",
            "backdrop_url",
            "start_date",
            "imdb_rating",
            "description",
        )
    return qs.prefetch_related(
        "gallery",
        Prefetch("cast", queryset=SeriesCast.objects.select_related("person").order_by("id")),
        Prefetch(
            "seasons",
            queryset=Season.objects.order_by("season_number").prefetch_related(
                Prefetch(
                    "episodes",
                    queryset=Episode.objects.order_by("episode_number").prefetch_related("downloads"),
                )
            ),
        ),
    )


def get_admin_series_queryset(*, action="list", is_ended=None):
    qs = Series.objects.all().order_by("-updated_at").prefetch_related("genres")
    if action == "list":
        qs = qs.annotate(seasons_count=Count("seasons", distinct=True))
    elif action == "retrieve":
        qs = qs.prefetch_related(
            "gallery",
            "downloads",
            "seasons",
            Prefetch("cast", queryset=SeriesCast.objects.select_related("person").order_by("id")),
        )
    if is_ended in ("true", "false"):
        qs = qs.filter(is_ended=is_ended == "true")
    return qs


def get_series_without_downloads_queryset():
    ct_series = ContentType.objects.get_for_model(Series)
    ct_episode = ContentType.objects.get_for_model(Episode)
    ct_season = ContentType.objects.get_for_model(Season)

    qs = Series.objects.exclude(
        Exists(Download.objects.filter(content_type=ct_series, object_id=OuterRef("pk")))
    )
    qs = qs.exclude(
        Exists(
            Episode.objects.filter(
                season__series=OuterRef("pk"),
                pk__in=Download.objects.filter(content_type=ct_episode).values("object_id"),
            )
        )
    )
    qs = qs.exclude(
        Exists(
            Season.objects.filter(
                series=OuterRef("pk"),
                pk__in=Download.objects.filter(content_type=ct_season).values("object_id"),
            )
        )
    )
    return qs


def get_admin_seasons_queryset(*, series_id=None):
    qs = (
        Season.objects.select_related("series")
        .order_by("season_number")
        .annotate(episodes_count=Count("episodes", distinct=True))
    )
    if series_id:
        qs = qs.filter(series_id=series_id)
    return qs


def get_admin_episodes_queryset(*, action="list", season_id=None, series_id=None):
    qs = Episode.objects.select_related("season", "season__series").order_by("episode_number")
    if action == "retrieve":
        qs = qs.prefetch_related("downloads")
    if season_id:
        qs = qs.filter(season_id=season_id)
    if series_id:
        qs = qs.filter(season__series_id=series_id)
    return qs
