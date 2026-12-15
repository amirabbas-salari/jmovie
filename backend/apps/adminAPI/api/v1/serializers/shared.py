from rest_framework import serializers

from apps.movies.models import Movie
from apps.people.models import Person
from apps.series.models import Episode, Series

DOWNLOAD_TARGET_MODELS = {"movie": Movie, "series": Series, "episode": Episode}


def _set_genres(instance, genres):
    if genres is not None:
        instance.genres.set(genres)


class AdminCastWriteSerializer(serializers.Serializer):
    person = serializers.PrimaryKeyRelatedField(queryset=Person.objects.all())
    role = serializers.ChoiceField(choices=["actor", "director", "writer"], default="actor")
    character_name = serializers.CharField(required=False, allow_blank=True, default="")


class AdminCastReadSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    person = serializers.SerializerMethodField()
    role = serializers.CharField()
    character_name = serializers.CharField()

    def get_person(self, obj) -> dict:
        p = obj.person
        return {
            "id": p.id,
            "name": p.name,
            "slug": p.slug,
            "profile_image_url": p.profile_image_url,
        }


class AdminGalleryWriteSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False)
    image_url = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    caption = serializers.CharField(required=False, allow_blank=True, default="")
    order = serializers.IntegerField(required=False, default=0)


class AdminGalleryReadSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ["id", "image", "image_url", "caption", "order"]
