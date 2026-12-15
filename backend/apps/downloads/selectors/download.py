from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.prefetch import GenericPrefetch
from rest_framework.exceptions import ValidationError

from apps.downloads.models import Download
from apps.movies.models import Movie
from apps.series.models import Episode, Season, Series


def get_public_downloads_queryset(*, content_type=None, object_id=None):
    qs = Download.objects.all()
    if content_type and object_id:
        try:
            ct = ContentType.objects.get(model=content_type)
        except ContentType.DoesNotExist:
            raise ValidationError("Invalid content_type")
        qs = qs.filter(content_type=ct, object_id=object_id)
    return qs


def get_admin_downloads_queryset(
    *, target_type=None, object_id=None, is_active=None, is_vip=None, url=None
):
    qs = (
        Download.objects.select_related("content_type")
        .prefetch_related(
            GenericPrefetch(
                "content_object",
                [
                    Movie.objects.only("id", "title"),
                    Series.objects.only("id", "title"),
                    Season.objects.select_related("series").only(
                        "id", "season_number", "series__title"
                    ),
                    Episode.objects.select_related("season__series").only(
                        "id",
                        "title",
                        "episode_number",
                        "season__season_number",
                        "season__series__title",
                    ),
                ],
            )
        )
        .order_by("-created_at")
    )
    if target_type:
        try:
            ct = ContentType.objects.get(model=target_type.lower())
        except ContentType.DoesNotExist:
            return qs.none()
        qs = qs.filter(content_type=ct)
        if object_id:
            qs = qs.filter(object_id=object_id)
    if is_active in ("true", "false"):
        qs = qs.filter(is_active=is_active == "true")
    if is_vip in ("true", "false"):
        qs = qs.filter(is_vip=is_vip == "true")
    if url:
        qs = qs.filter(url=url)
    return qs


def get_orphan_downloads_queryset():
    """دانلودهایی که هدفشان (فیلم/سریال/فصل/قسمت) دیگر وجود ندارد."""
    orphan_ids = []
    used_ct_ids = Download.objects.values_list("content_type_id", flat=True).distinct()
    for ct in ContentType.objects.filter(id__in=used_ct_ids):
        rows = Download.objects.filter(content_type=ct)
        model = ct.model_class()
        if model is None:
            orphan_ids.extend(rows.values_list("id", flat=True))
            continue
        existing_ids = model.objects.values_list("id", flat=True)
        orphan_ids.extend(rows.exclude(object_id__in=existing_ids).values_list("id", flat=True))
    return Download.objects.filter(id__in=orphan_ids)
