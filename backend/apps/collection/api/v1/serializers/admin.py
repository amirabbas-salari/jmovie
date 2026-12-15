from django.contrib.contenttypes.models import ContentType
from rest_framework import serializers

from apps.collection.models import Collection, CollectionItem
from apps.movies.models import Movie
from apps.series.models import Series


class AdminCollectionItemSerializer(serializers.ModelSerializer):
    target_type = serializers.SerializerMethodField()
    target_title = serializers.SerializerMethodField()
    content_type = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = CollectionItem
        fields = ["id", "collection", "content_type", "target_type", "target_title", "object_id", "order"]
        read_only_fields = ["id"]

    def get_target_type(self, obj) -> str | None:
        return obj.content_type.model if obj.content_type_id else None

    def get_target_title(self, obj) -> str:
        target = obj.content_object
        return str(target) if target is not None else f"حذف‌شده #{obj.object_id}"

    def validate(self, attrs):
        model_name = attrs.pop("content_type", None)
        if model_name:
            model = {"movie": Movie, "series": Series}.get(str(model_name).lower())
            if model is None:
                raise serializers.ValidationError({"content_type": "فقط فیلم یا سریال مجاز است."})
            object_id = attrs.get("object_id", getattr(self.instance, "object_id", None))
            if object_id is None or not model.objects.filter(pk=object_id).exists():
                raise serializers.ValidationError({"object_id": "آیتم انتخاب‌شده وجود ندارد."})
            attrs["content_type"] = ContentType.objects.get_for_model(model)
        return attrs


class AdminCollectionSerializer(serializers.ModelSerializer):
    items = AdminCollectionItemSerializer(many=True, read_only=True)
    items_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Collection
        fields = [
            "id", "tmdb_id", "title", "slug", "description", "poster",
            "poster_url", "backdrop", "backdrop_url", "order", "is_active",
            "items", "items_count", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class AdminCollectionListSerializer(serializers.ModelSerializer):
    items_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Collection
        fields = [
            "id", "title", "slug", "poster", "poster_url",
            "order", "is_active", "items_count", "updated_at",
        ]
