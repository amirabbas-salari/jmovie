from rest_framework import serializers

from apps.genres.models import Genre

GENRE_MEDIA_LIMIT = 60


class GenreMinimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ("id", "name", "slug")


class GenreSerializer(serializers.ModelSerializer):
    movies = serializers.SerializerMethodField()
    series = serializers.SerializerMethodField()

    class Meta:
        model = Genre
        fields = ("id", "name", "slug", "movies", "series")

    def get_movies(self, obj) -> list[dict]:
        from apps.movies.api.v1.serializers import MovieListSerializer

        qs = obj.movies.all()[:GENRE_MEDIA_LIMIT]
        return MovieListSerializer(qs, many=True, context=self.context).data

    def get_series(self, obj) -> list[dict]:
        from apps.series.api.v1.serializers import SeriesListSerializer

        qs = obj.series.all()[:GENRE_MEDIA_LIMIT]
        return SeriesListSerializer(qs, many=True, context=self.context).data
