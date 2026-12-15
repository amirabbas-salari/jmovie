from rest_framework import serializers

from apps.downloads.api.v1.serializers import DownloadSerializer
from apps.genres.api.v1.serializers import GenreMinimalSerializer
from apps.movies.models import Movie, MovieCast, MovieGalleryImage
from apps.people.api.v1.serializers import PersonSerializer
from core.utils import truncate_description


class MovieGalleryImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = MovieGalleryImage
        fields = ["id", "image", "image_url", "caption", "order"]


class MovieListSerializer(serializers.ModelSerializer):
    genres = GenreMinimalSerializer(many=True)
    description = serializers.SerializerMethodField()

    def get_description(self, obj) -> str:
        return truncate_description(obj.description)

    class Meta:
        model = Movie
        fields = [
            "id",
            "title",
            "original_title",
            "year",
            "description",
            "runtime",
            "imdb_rating",
            "slug",
            "poster_url",
            "backdrop_url",
            "genres",
            "country",
            "release_date",
        ]


class MovieCastSerializer(serializers.ModelSerializer):
    person = PersonSerializer()

    class Meta:
        model = MovieCast
        fields = ["person", "role", "character_name"]


class MovieDetailSerializer(serializers.ModelSerializer):
    genres = GenreMinimalSerializer(many=True)
    cast = MovieCastSerializer(source="movie_cast", many=True, read_only=True)
    downloads = DownloadSerializer(many=True, read_only=True)
    gallery = MovieGalleryImageSerializer(many=True, read_only=True)

    class Meta:
        model = Movie
        fields = "__all__"
