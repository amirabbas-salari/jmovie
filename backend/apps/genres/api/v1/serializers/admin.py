from rest_framework import serializers

from apps.genres.models import Genre


class AdminGenreSerializer(serializers.ModelSerializer):
    movies_count = serializers.IntegerField(read_only=True, required=False)
    series_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Genre
        fields = [
            "id", "name", "slug", "description", "is_active", "tmdb_id",
            "movies_count", "series_count", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
