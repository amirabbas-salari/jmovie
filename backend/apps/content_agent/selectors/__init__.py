from collections import defaultdict

from django.contrib.contenttypes.models import ContentType
from django.db.models import Count

from apps.content_agent.models import AgentImportedItem, AgentRun, AgentSettings
from apps.downloads.models import Download
from apps.movies.models import Movie
from apps.series.models import Episode, Season, Series


def get_agent_settings():
    return AgentSettings.load()


def get_recent_runs(*, limit: int = 30):
    return AgentRun.objects.select_related("triggered_by")[:limit]


def get_drafts_queryset(*, status_param: str = "pending", media_type: str | None = None):
    qs = AgentImportedItem.objects.all()
    if status_param != "all":
        qs = qs.filter(status=status_param)
    if media_type in ("movie", "series"):
        qs = qs.filter(media_type=media_type)
    return qs


def get_draft_status_counts():
    rows = AgentImportedItem.objects.values("status").annotate(total=Count("id"))
    counts = {"pending": 0, "approved": 0, "rejected": 0}
    for row in rows:
        if row["status"] in counts:
            counts[row["status"]] = row["total"]
    return counts


def attach_draft_metrics(items):
    """محاسبه‌ی گروهی تعداد دانلود/فصل/قسمت برای حذف کامل N+1 در لیست پیش‌نویس‌ها."""
    items = list(items)
    if not items:
        return items

    movie_ids = [it.object_id for it in items if it.object_id and it.media_type == "movie"]
    series_ids = [it.object_id for it in items if it.object_id and it.media_type == "series"]

    existing_movies = set(Movie.objects.filter(id__in=movie_ids).values_list("id", flat=True))
    existing_series = set(Series.objects.filter(id__in=series_ids).values_list("id", flat=True))

    movie_dl_counts = {}
    if existing_movies:
        movie_ct = ContentType.objects.get_for_model(Movie)
        for row in (
            Download.objects.filter(content_type=movie_ct, object_id__in=existing_movies)
            .values("object_id")
            .annotate(total=Count("id"))
        ):
            movie_dl_counts[row["object_id"]] = row["total"]

    seasons_counts = defaultdict(int)
    episodes_counts = defaultdict(int)
    series_dl_counts = defaultdict(int)
    if existing_series:
        for row in (
            Season.objects.filter(series_id__in=existing_series)
            .values("series_id")
            .annotate(total=Count("id"))
        ):
            seasons_counts[row["series_id"]] = row["total"]

        ep_rows = list(
            Episode.objects.filter(season__series_id__in=existing_series).values_list(
                "id", "season__series_id"
            )
        )
        ep_to_series = {}
        for ep_id, s_id in ep_rows:
            ep_to_series[ep_id] = s_id
            episodes_counts[s_id] += 1

        series_ct = ContentType.objects.get_for_model(Series)
        for row in (
            Download.objects.filter(content_type=series_ct, object_id__in=existing_series)
            .values("object_id")
            .annotate(total=Count("id"))
        ):
            series_dl_counts[row["object_id"]] += row["total"]

        if ep_to_series:
            ep_ct = ContentType.objects.get_for_model(Episode)
            for row in (
                Download.objects.filter(content_type=ep_ct, object_id__in=ep_to_series.keys())
                .values("object_id")
                .annotate(total=Count("id"))
            ):
                s_id = ep_to_series.get(row["object_id"])
                if s_id is not None:
                    series_dl_counts[s_id] += row["total"]

    for it in items:
        if it.media_type == "movie":
            it._prefetched_downloads_count = (
                movie_dl_counts.get(it.object_id, 0) if it.object_id in existing_movies else 0
            )
            it._prefetched_seasons_count = None
            it._prefetched_episodes_count = None
        else:
            exists = it.object_id in existing_series
            it._prefetched_downloads_count = series_dl_counts.get(it.object_id, 0) if exists else 0
            it._prefetched_seasons_count = seasons_counts.get(it.object_id, 0) if exists else 0
            it._prefetched_episodes_count = episodes_counts.get(it.object_id, 0) if exists else 0
    return items
