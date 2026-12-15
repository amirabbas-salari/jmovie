from rest_framework import serializers

from apps.adminAPI.api.v1.serializers.shared import (
    AdminCastReadSerializer,
    AdminCastWriteSerializer,
    AdminGalleryReadSerializer,
    AdminGalleryWriteSerializer,
)
from apps.downloads.api.v1.serializers import AdminDownloadSerializer
from apps.genres.models import Genre
from apps.movies.models import Movie, MovieGalleryImage
from apps.movies.services import create_movie, update_movie


class MovieGalleryReadSerializer(AdminGalleryReadSerializer):
    class Meta(AdminGalleryReadSerializer.Meta):
        model = MovieGalleryImage


class AdminMovieListSerializer(serializers.ModelSerializer):
    genres = serializers.SerializerMethodField()
    poster_display = serializers.SerializerMethodField()

    class Meta:
        model = Movie
        fields = [
            "id", "title", "original_title", "slug", "year", "release_date",
            "imdb_rating", "imdb_id", "tmdb_id", "views", "is_active",
            "genres", "poster_display", "updated_at",
        ]

    def get_genres(self, obj) -> list[dict]:
        return [{"id": g.id, "name": g.name} for g in obj.genres.all()]

    def get_poster_display(self, obj) -> str | None:
        if obj.poster:
            return obj.poster.url
        return obj.poster_url or None


class AdminMovieSerializer(serializers.ModelSerializer):
    genres = serializers.SerializerMethodField(read_only=True)
    genre_ids = serializers.PrimaryKeyRelatedField(
        queryset=Genre.objects.all(), many=True, write_only=True,
        source="genres", required=False,
    )
    cast = AdminCastReadSerializer(source="movie_cast", many=True, read_only=True)
    cast_items = AdminCastWriteSerializer(many=True, write_only=True, required=False)
    gallery = MovieGalleryReadSerializer(many=True, read_only=True)
    gallery_items = AdminGalleryWriteSerializer(many=True, write_only=True, required=False)
    downloads = AdminDownloadSerializer(many=True, read_only=True)
    comments_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Movie
        fields = "__all__"

    def get_genres(self, obj) -> list[dict]:
        return [{"id": g.id, "name": g.name, "slug": g.slug} for g in obj.genres.all()]

    def get_comments_count(self, obj) -> int:
        return obj.comments.count()

    def create(self, validated_data):
        genres = validated_data.pop("genres", None)
        cast_items = validated_data.pop("cast_items", None)
        gallery_items = validated_data.pop("gallery_items", None)
        return create_movie(
            validated_data=validated_data,
            genres=genres,
            cast_items=cast_items,
            gallery_items=gallery_items,
        )

    def update(self, instance, validated_data):
        genres = validated_data.pop("genres", None)
        cast_items = validated_data.pop("cast_items", None)
        gallery_items = validated_data.pop("gallery_items", None)
        return update_movie(
            instance,
            validated_data=validated_data,
            genres=genres,
            cast_items=cast_items,
            gallery_items=gallery_items,
        )
