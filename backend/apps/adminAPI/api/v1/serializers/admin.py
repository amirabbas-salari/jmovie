from django.contrib.auth.models import Group, Permission
from rest_framework import serializers

from apps.adminAPI.models import AdminAuditLog


class AdminRoleSerializer(serializers.ModelSerializer):
    permission_ids = serializers.PrimaryKeyRelatedField(
        queryset=Permission.objects.all(), many=True, source="permissions", required=False
    )
    permissions_detail = serializers.SerializerMethodField(read_only=True)
    users_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Group
        fields = ["id", "name", "permission_ids", "permissions_detail", "users_count"]

    def get_permissions_detail(self, obj) -> list[dict]:
        return [
            {
                "id": p.id,
                "codename": f"{p.content_type.app_label}.{p.codename}",
                "name": p.name,
            }
            for p in obj.permissions.all()
        ]

    def get_users_count(self, obj) -> int:
        return obj.user_set.count()


class PermissionCatalogSerializer(serializers.ModelSerializer):
    app_label = serializers.CharField(source="content_type.app_label", read_only=True)
    model = serializers.CharField(source="content_type.model", read_only=True)
    full_codename = serializers.SerializerMethodField()

    class Meta:
        model = Permission
        fields = ["id", "name", "codename", "full_codename", "app_label", "model"]

    def get_full_codename(self, obj) -> str:
        return f"{obj.content_type.app_label}.{obj.codename}"


class AdminAuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdminAuditLog
        fields = [
            "id",
            "user",
            "username",
            "action",
            "model_label",
            "object_id",
            "object_repr",
            "changes",
            "ip_address",
            "created_at",
        ]


class AdminMeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    email = serializers.EmailField()
    avatar = serializers.SerializerMethodField()
    is_staff = serializers.BooleanField()
    is_superuser = serializers.BooleanField()
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    def get_avatar(self, obj) -> str | None:
        if obj.avatar:
            request = self.context.get("request")
            url = obj.avatar.url
            return request.build_absolute_uri(url) if request else url
        return None

    def get_roles(self, obj) -> list[dict]:
        return [{"id": g.id, "name": g.name} for g in obj.groups.all()]

    def get_permissions(self, obj) -> list[str]:
        if obj.is_superuser:
            return ["*"]
        return sorted(obj.get_all_permissions())
