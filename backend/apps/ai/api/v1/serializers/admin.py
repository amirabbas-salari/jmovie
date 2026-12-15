from rest_framework import serializers

from apps.ai.models import MovieRequest


class AdminMovieRequestSerializer(serializers.ModelSerializer):
    requested_by_username = serializers.CharField(
        source="requested_by.username", read_only=True, default=None
    )

    class Meta:
        model = MovieRequest
        fields = [
            "id",
            "title",
            "imdb_id",
            "year",
            "media_type",
            "requested_by",
            "requested_by_username",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "requested_by", "requested_by_username", "created_at", "updated_at"]
