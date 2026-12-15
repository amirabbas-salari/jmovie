from rest_framework import serializers

from apps.downloads.api.v1.serializers import DownloadSerializer
from apps.genres.api.v1.serializers import GenreMinimalSerializer
from apps.people.api.v1.serializers import PersonSerializer
from apps.series.models import Episode, Season, Series, SeriesCast, SeriesGalleryImage
from core.utils import truncate_description


class SeriesListSerializer(serializers.ModelSerializer):
    genres = GenreMinimalSerializer(many=True)
    description = serializers.SerializerMethodField()

    def get_description(self, obj) -> str:
        return truncate_description(obj.description)

    class Meta:
        model = Series
        fields = [
            "id",
            "title",
            "original_title",
            "slug",
            "poster_url",
            "backdrop_url",
            "year",
            "imdb_rating",
            "genres",
            "description",
        ]


class SeriesCastSerializer(serializers.ModelSerializer):
    person = PersonSerializer()

    class Meta:
        model = SeriesCast
        fields = ["person", "role", "character_name"]


class EpisodeSerializer(serializers.ModelSerializer):
    downloads = DownloadSerializer(many=True, read_only=True)

    class Meta:
        model = Episode
        fields = "__all__"


class SeasonSerializer(serializers.ModelSerializer):
    episodes = EpisodeSerializer(many=True)

    class Meta:
        model = Season
        fields = "__all__"


class SeriesGallerySerializer(serializers.ModelSerializer):
    class Meta:
        model = SeriesGalleryImage
        fields = ["id", "image", "image_url", "caption", "order"]


class SeriesDetailSerializer(serializers.ModelSerializer):
    genres = GenreMinimalSerializer(many=True)
    cast = SeriesCastSerializer(many=True)
    seasons = SeasonSerializer(many=True)
    gallery = SeriesGallerySerializer(many=True, read_only=True)

    class Meta:
        model = Series
        fields = "__all__"
