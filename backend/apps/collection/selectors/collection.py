from django.contrib.contenttypes.prefetch import GenericPrefetch
from django.db.models import Count, Prefetch, prefetch_related_objects

from apps.collection.models import Collection, CollectionItem
from apps.movies.models import Movie
from apps.series.models import Series


def _items_prefetch():
    return Prefetch(
        "items",
        queryset=CollectionItem.objects.order_by("order", "id").prefetch_related("content_object"),
    )


def prefetch_collection_preview_genres(collections):
    movies, series = [], []
    for collection in collections:
        for item in collection.items.all():
            obj = item.content_object
            if isinstance(obj, Movie):
                movies.append(obj)
            elif isinstance(obj, Series):
                series.append(obj)
    if movies:
        prefetch_related_objects(movies, "genres")
    if series:
        prefetch_related_objects(series, "genres")


def get_public_collections_queryset(*, active_only=False):
    qs = (
        Collection.objects.annotate(items_count=Count("items"))
        .prefetch_related(_items_prefetch())
        .order_by("order", "-created_at")
    )
    if active_only:
        qs = qs.filter(is_active=True)
    return qs


def get_admin_collections_queryset(*, for_detail=False):
    qs = Collection.objects.all().order_by("order", "title").annotate(
        items_count=Count("items", distinct=True)
    )
    if for_detail:
        qs = qs.prefetch_related(
            Prefetch(
                "items",
                queryset=CollectionItem.objects.select_related("content_type")
                .order_by("order", "id")
                .prefetch_related(
                    GenericPrefetch(
                        "content_object",
                        [Movie.objects.only("id", "title"), Series.objects.only("id", "title")],
                    )
                ),
            )
        )
    return qs


def get_admin_collection_items_queryset(*, collection_id=None):
    qs = (
        CollectionItem.objects.select_related("collection", "content_type")
        .prefetch_related(
            GenericPrefetch(
                "content_object",
                [Movie.objects.only("id", "title"), Series.objects.only("id", "title")],
            )
        )
        .order_by("order", "id")
    )
    if collection_id:
        qs = qs.filter(collection_id=collection_id)
    return qs
