from django.db import transaction

from apps.series.models import Series, SeriesCast, SeriesGalleryImage


def sync_series_cast(series: Series, items):
    SeriesCast.objects.filter(series=series).delete()
    rows = [
        SeriesCast(
            series=series,
            person=item["person"],
            role=item["role"],
            character_name=item.get("character_name", ""),
        )
        for item in items
    ]
    if rows:
        SeriesCast.objects.bulk_create(rows)


def sync_series_gallery(series: Series, items):
    SeriesGalleryImage.objects.filter(series=series).delete()
    rows = [
        SeriesGalleryImage(
            series=series,
            image_url=item.get("image_url") or None,
            caption=item.get("caption", ""),
            order=item.get("order", 0),
        )
        for item in items
    ]
    if rows:
        SeriesGalleryImage.objects.bulk_create(rows)


@transaction.atomic
def create_series(*, validated_data, genres=None, cast_items=None, gallery_items=None):
    series = Series.objects.create(**validated_data)
    if genres is not None:
        series.genres.set(genres)
    if cast_items is not None:
        sync_series_cast(series, cast_items)
    if gallery_items is not None:
        sync_series_gallery(series, gallery_items)
    return series


@transaction.atomic
def update_series(instance: Series, *, validated_data, genres=None, cast_items=None, gallery_items=None):
    for attr, value in validated_data.items():
        setattr(instance, attr, value)
    instance.save()
    if genres is not None:
        instance.genres.set(genres)
    if cast_items is not None:
        sync_series_cast(instance, cast_items)
    if gallery_items is not None:
        sync_series_gallery(instance, gallery_items)
    return instance


@transaction.atomic
def toggle_series_active(series: Series) -> Series:
    series.is_active = not series.is_active
    series.save(update_fields=["is_active", "updated_at"])
    return series
