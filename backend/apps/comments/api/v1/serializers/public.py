from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from rest_framework import serializers

from apps.comments.models import Comment

User = get_user_model()

MAX_COMMENT_LENGTH = 2000
ALLOWED_COMMENT_MODELS = {"movie", "series", "episode"}


class CommentUserSerializer(serializers.ModelSerializer):
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "avatar"]

    def get_avatar(self, obj) -> str | None:
        if not obj.avatar:
            return None
        request = self.context.get("request")
        url = obj.avatar.url
        return request.build_absolute_uri(url) if request else url


class CommentSerializer(serializers.ModelSerializer):
    user = CommentUserSerializer(read_only=True)
    replies = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "user", "text", "parent", "replies", "created_at")
        read_only_fields = ("id", "user", "created_at", "replies")

    def validate_text(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("متن کامنت نباید خالی باشد.")
        if len(value) > MAX_COMMENT_LENGTH:
            raise serializers.ValidationError(
                f"متن کامنت نباید بیشتر از {MAX_COMMENT_LENGTH} نویسه باشد."
            )
        return value

    def get_replies(self, obj) -> list[dict]:
        qs = obj.replies.filter(is_active=True, is_approved=True)
        return CommentSerializer(qs, many=True, context=self.context).data


class _CommentContentTypeField(serializers.PrimaryKeyRelatedField):
    def to_internal_value(self, data):
        if isinstance(data, str) and not data.isdigit():
            model_name = data.strip().lower()
            if model_name not in ALLOWED_COMMENT_MODELS:
                raise serializers.ValidationError("نوع محتوا مجاز نیست.")
            try:
                return ContentType.objects.get(model=model_name)
            except ContentType.DoesNotExist as exc:
                raise serializers.ValidationError("نوع محتوا یافت نشد.") from exc
        return super().to_internal_value(data)


class CommentCreateSerializer(serializers.ModelSerializer):
    content_type = _CommentContentTypeField(queryset=ContentType.objects.all())

    class Meta:
        model = Comment
        fields = ("id", "text", "parent", "content_type", "object_id")
        read_only_fields = ("id",)

    def validate_text(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("متن کامنت نباید خالی باشد.")
        if len(value) > MAX_COMMENT_LENGTH:
            raise serializers.ValidationError(
                f"متن کامنت نباید بیشتر از {MAX_COMMENT_LENGTH} نویسه باشد."
            )
        return value

    def validate_content_type(self, value):
        if value.model not in ALLOWED_COMMENT_MODELS:
            raise serializers.ValidationError("نوع محتوا مجاز نیست.")
        return value

    def validate(self, data):
        parent = data.get("parent")
        if parent is not None:
            if (
                parent.content_type_id != data["content_type"].id
                or parent.object_id != data["object_id"]
            ):
                raise serializers.ValidationError(
                    {"parent": "کامنت والد متعلق به این مدیا نیست."}
                )
        return data

    def create(self, validated_data):
        request = self.context["request"]
        validated_data["user"] = request.user
        return super().create(validated_data)
