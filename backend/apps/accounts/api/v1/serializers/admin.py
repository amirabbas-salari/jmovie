from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from core.permissions import ensure_superuser_for_privilege_escalation

User = get_user_model()


class AdminUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=False)
    role_ids = serializers.PrimaryKeyRelatedField(
        queryset=Group.objects.all(), many=True, source="groups", required=False,
    )
    roles = serializers.SerializerMethodField(read_only=True)
    permissions = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name", "phone",
            "avatar", "password", "is_active", "is_staff", "is_superuser",
            "is_vip", "role_ids", "roles", "permissions",
            "date_joined", "last_login",
        ]
        read_only_fields = ["id", "date_joined", "last_login"]

    def get_roles(self, obj) -> list[dict]:
        return [{"id": g.id, "name": g.name} for g in obj.groups.all()]

    def get_permissions(self, obj) -> list[str]:
        if obj.is_superuser:
            return ["*"]
        return sorted(obj.get_all_permissions())

    def validate_password(self, value):
        validate_password(value)
        return value

    def _check_privileges(self, validated_data):
        request = self.context.get("request")
        if request is not None:
            ensure_superuser_for_privilege_escalation(request, validated_data, self.instance)

    def create(self, validated_data):
        self._check_privileges(validated_data)
        password = validated_data.pop("password", None)
        if not password:
            raise serializers.ValidationError({"password": "برای ساخت کاربر، رمز عبور الزامی است."})
        groups = validated_data.pop("groups", [])
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        if groups:
            user.groups.set(groups)
        return user

    def update(self, instance, validated_data):
        self._check_privileges(validated_data)
        password = validated_data.pop("password", None)
        groups = validated_data.pop("groups", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        if groups is not None:
            instance.groups.set(groups)
        return instance
