from rest_framework import serializers

from apps.adminAPI.api.v1.serializers.shared import (
    AdminCastReadSerializer,
    AdminCastWriteSerializer,
    AdminGalleryReadSerializer,
    AdminGalleryWriteSerializer,
)
from apps.downloads.api.v1.serializers import AdminDownloadSerializer
from apps.genres.models import Genre
from apps.series.models import Episode, Season, Series, SeriesGalleryImage
from apps.series.services import create_series, update_series


class SeriesGalleryReadSerializer(AdminGalleryReadSerializer):
    class Meta(AdminGalleryReadSerializer.Meta):
        model = SeriesGalleryImage


class AdminSeriesListSerializer(serializers.ModelSerializer):
    genres = serializers.SerializerMethodField()
    poster_display = serializers.SerializerMethodField()
    seasons_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Series
        fields = [
            "id", "title", "original_title", "slug", "start_date", "imdb_rating",
            "imdb_id", "tmdb_id", "views", "is_ended", "is_active",
            "number_of_seasons", "number_of_episodes", "seasons_count",
            "genres", "poster_display", "updated_at",
        ]

    def get_genres(self, obj) -> list[dict]:
        return [{"id": g.id, "name": g.name} for g in obj.genres.all()]

    def get_poster_display(self, obj) -> str | None:
        if obj.poster:
            return obj.poster.url
        return obj.poster_url or None


class AdminSeriesSerializer(serializers.ModelSerializer):
    genres = serializers.SerializerMethodField(read_only=True)
    genre_ids = serializers.PrimaryKeyRelatedField(
        queryset=Genre.objects.all(), many=True, write_only=True,
        source="genres", required=False,
    )
    cast = AdminCastReadSerializer(many=True, read_only=True)
    cast_items = AdminCastWriteSerializer(many=True, write_only=True, required=False)
    gallery = SeriesGalleryReadSerializer(many=True, read_only=True)
    gallery_items = AdminGalleryWriteSerializer(many=True, write_only=True, required=False)
    downloads = AdminDownloadSerializer(many=True, read_only=True)
    comments_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Series
        fields = "__all__"

    def get_genres(self, obj) -> list[dict]:
        return [{"id": g.id, "name": g.name, "slug": g.slug} for g in obj.genres.all()]

    def get_comments_count(self, obj) -> int:
        return obj.comments.count()

    def create(self, validated_data):
        genres = validated_data.pop("genres", None)
        cast_items = validated_data.pop("cast_items", None)
        gallery_items = validated_data.pop("gallery_items", None)
        return create_series(
            validated_data=validated_data,
            genres=genres,
            cast_items=cast_items,
            gallery_items=gallery_items,
        )

    def update(self, instance, validated_data):
        genres = validated_data.pop("genres", None)
        cast_items = validated_data.pop("cast_items", None)
        gallery_items = validated_data.pop("gallery_items", None)
        return update_series(
            instance,
            validated_data=validated_data,
            genres=genres,
            cast_items=cast_items,
            gallery_items=gallery_items,
        )


class AdminSeasonSerializer(serializers.ModelSerializer):
    episodes_count = serializers.IntegerField(read_only=True, required=False)
    series_title = serializers.CharField(source="series.title", read_only=True)

    class Meta:
        model = Season
        fields = [
            "id", "series", "series_title", "season_number", "title",
            "description", "release_date", "poster", "episodes_count",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class AdminEpisodeSerializer(serializers.ModelSerializer):
    season_number = serializers.IntegerField(source="season.season_number", read_only=True)
    series_id = serializers.IntegerField(source="season.series_id", read_only=True)
    series_title = serializers.CharField(source="season.series.title", read_only=True)
    downloads = AdminDownloadSerializer(many=True, read_only=True)

    class Meta:
        model = Episode
        fields = [
            "id", "season", "season_number", "series_id", "series_title",
            "episode_number", "title", "description", "runtime", "air_date",
            "tmdb_id", "vote_average", "vote_count", "still_image",
            "still_image_url", "downloads", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
