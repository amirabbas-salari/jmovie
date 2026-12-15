from rest_framework import serializers

from apps.comments.models import Comment


class AdminCommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    target_type = serializers.SerializerMethodField()
    target_title = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            "id", "user", "username", "text", "parent", "is_active",
            "is_approved", "target_type", "target_title", "object_id",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "user", "created_at", "updated_at"]

    def get_target_type(self, obj) -> str | None:
        return obj.content_type.model if obj.content_type_id else None

    def get_target_title(self, obj) -> str:
        target = obj.content_object
        return str(target) if target is not None else f"حذف‌شده #{obj.object_id}"
