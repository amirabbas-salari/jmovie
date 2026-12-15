from rest_framework import serializers

from apps.downloads.models import Download


class DownloadSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    def get_url(self, obj) -> str | None:
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        if obj.is_vip and not getattr(request.user, "is_vip", False):
            return None
        return obj.url

    class Meta:
        model = Download
        fields = "__all__"
