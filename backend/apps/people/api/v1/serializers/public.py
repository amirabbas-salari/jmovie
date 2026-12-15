from rest_framework import serializers

from apps.people.models import Person, PersonImage
from apps.people.selectors import get_person_actor_movies

MAX_FILMOGRAPHY_ITEMS = 40


class PersonImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PersonImage
        fields = ("id", "image", "is_primary")


class PersonListSerializer(serializers.ModelSerializer):
    display_image = serializers.ReadOnlyField()

    class Meta:
        model = Person
        fields = (
            "id",
            "tmdb_id",
            "name",
            "original_name",
            "slug",
            "profile_image_url",
            "display_image",
            "popularity",
        )


class PersonSerializer(serializers.ModelSerializer):
    gallery = PersonImageSerializer(many=True, read_only=True, source="images")
    display_image = serializers.ReadOnlyField()
    movies = serializers.SerializerMethodField()

    class Meta:
        model = Person
        fields = (
            "id",
            "tmdb_id",
            "name",
            "original_name",
            "slug",
            "biography",
            "birth_date",
            "death_date",
            "place_of_birth",
            "profile_image_url",
            "display_image",
            "gallery",
            "popularity",
            "movies",
        )

    def get_movies(self, obj) -> list[dict]:
        from apps.movies.api.v1.serializers import MovieListSerializer

        movies = get_person_actor_movies(obj, limit=MAX_FILMOGRAPHY_ITEMS)
        return MovieListSerializer(movies, many=True, context=self.context).data
