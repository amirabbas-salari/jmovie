from django.contrib.contenttypes.models import ContentType
from rest_framework import serializers

from apps.downloads.models import Download
from apps.movies.models import Movie
from apps.series.models import Episode, Series

DOWNLOAD_TARGET_MODELS = {"movie": Movie, "series": Series, "episode": Episode}


class AdminDownloadSerializer(serializers.ModelSerializer):
    target_type = serializers.SerializerMethodField()
    target_title = serializers.SerializerMethodField()
    content_type = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Download
        fields = [
            "id", "content_type", "target_type", "target_title", "object_id",
            "title", "quality", "language", "subtitle", "size", "url",
            "is_vip", "is_active", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_target_type(self, obj) -> str | None:
        return obj.content_type.model if obj.content_type_id else None

    def get_target_title(self, obj) -> str | None:
        target = obj.content_object
        return str(target) if target is not None else f"حذف‌شده #{obj.object_id}"

    def validate(self, attrs):
        model_name = attrs.pop("content_type", None)
        if self.instance is None and not model_name:
            raise serializers.ValidationError({"content_type": "نوع هدف (فیلم/سریال/قسمت) الزامی است."})
        if model_name:
            model = DOWNLOAD_TARGET_MODELS.get(str(model_name).lower())
            if model is None:
                raise serializers.ValidationError({"content_type": "نوع هدف معتبر نیست."})
            object_id = attrs.get("object_id", getattr(self.instance, "object_id", None))
            if object_id is None or not model.objects.filter(pk=object_id).exists():
                raise serializers.ValidationError({"object_id": "هدف انتخاب‌شده وجود ندارد."})
            attrs["content_type"] = ContentType.objects.get_for_model(model)
        return attrs
