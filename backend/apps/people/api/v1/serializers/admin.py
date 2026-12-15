from rest_framework import serializers

from apps.people.models import Person


class AdminPersonSerializer(serializers.ModelSerializer):
    display_image = serializers.ReadOnlyField()

    class Meta:
        model = Person
        fields = "__all__"
        read_only_fields = ["id", "created_at", "updated_at"]


class AdminPersonListSerializer(serializers.ModelSerializer):
    display_image = serializers.ReadOnlyField()

    class Meta:
        model = Person
        fields = [
            "id", "name", "original_name", "slug", "tmdb_id",
            "popularity", "birth_date", "display_image", "updated_at",
        ]
