from rest_framework import serializers

from core.models import SupportMessage


class SupportMessageCreateSerializer(serializers.ModelSerializer):
    website = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = SupportMessage
        fields = ["category", "name", "email", "subject", "message", "meta", "website"]

    def validate_message(self, value):
        value = (value or "").strip()
        if len(value) < 5:
            raise serializers.ValidationError("متن پیام خیلی کوتاه است.")
        if len(value) > 5000:
            raise serializers.ValidationError("متن پیام بیش از حد طولانی است.")
        return value

    def validate_meta(self, value):
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise serializers.ValidationError("meta باید آبجکت باشد.")
        return {str(k)[:50]: str(v)[:300] for k, v in value.items()}


class AdminSupportMessageSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = SupportMessage
        fields = [
            "id",
            "category",
            "category_display",
            "name",
            "email",
            "subject",
            "message",
            "meta",
            "ip_address",
            "is_read",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "category",
            "category_display",
            "name",
            "email",
            "subject",
            "message",
            "meta",
            "ip_address",
            "created_at",
            "updated_at",
        ]
