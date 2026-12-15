from drf_spectacular.utils import PolymorphicProxySerializer, extend_schema_field
from rest_framework import serializers

from apps.collection.models import Collection, CollectionItem
from apps.movies.api.v1.serializers import MovieListSerializer
from apps.movies.models import Movie
from apps.series.api.v1.serializers import SeriesListSerializer
from apps.series.models import Series


class CollectionItemSerializer(serializers.ModelSerializer):
    media = serializers.SerializerMethodField()

    class Meta:
        model = CollectionItem
        fields = ("id", "order", "media")

    @extend_schema_field(
        PolymorphicProxySerializer(
            component_name="CollectionMedia",
            serializers=[MovieListSerializer, SeriesListSerializer],
            resource_type_field_name=None,
        )
    )
    def get_media(self, obj) -> dict | None:
        if isinstance(obj.content_object, Movie):
            return {
                **MovieListSerializer(obj.content_object, context=self.context).data,
                "media_type": "movie",
            }
        if isinstance(obj.content_object, Series):
            return {
                **SeriesListSerializer(obj.content_object, context=self.context).data,
                "media_type": "series",
            }
        return None


class CollectionListSerializer(serializers.ModelSerializer):
    items_count = serializers.IntegerField(read_only=True)
    items_preview = serializers.SerializerMethodField()

    class Meta:
        model = Collection
        fields = (
            "id", "title", "slug", "poster", "poster_url",
            "backdrop_url", "items_count", "items_preview",
        )

    @extend_schema_field(
        PolymorphicProxySerializer(
            component_name="CollectionMedia",
            serializers=[MovieListSerializer, SeriesListSerializer],
            resource_type_field_name=None,
        )
    )
    def get_items_preview(self, obj):
        # items از قبل در selector با order_by("order", "id") prefetch شده‌اند؛
        # استفاده از list(obj.items.all())[:4] از زدن کوئری جدید و N+1 جلوگیری می‌کند.
        items = list(obj.items.all())[:4]
        return CollectionItemSerializer(items, many=True, context=self.context).data


class CollectionDetailSerializer(serializers.ModelSerializer):
    items = CollectionItemSerializer(many=True, read_only=True)
    items_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Collection
        fields = (
            "id", "title", "slug", "description",
            "poster", "poster_url", "backdrop", "backdrop_url",
            "items", "items_count",
        )
