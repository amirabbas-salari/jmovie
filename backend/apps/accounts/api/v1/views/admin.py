from django.contrib.auth import get_user_model
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.accounts.api.v1.filters import AdminUserFilter
from apps.accounts.api.v1.serializers import AdminUserSerializer
from apps.accounts.selectors import get_admin_users_queryset
from apps.accounts.services import assign_user_roles, toggle_user_active
from apps.adminAPI.api.v1.views.base import AdminModelViewSet
from apps.adminAPI.models import AdminAuditLog

User = get_user_model()


class AdminUserViewSet(AdminModelViewSet):
    queryset = User.objects.prefetch_related("groups", "user_permissions").order_by("-date_joined")
    serializer_class = AdminUserSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = AdminUserFilter
    search_fields = ["username", "email", "first_name", "last_name", "phone"]
    ordering_fields = ["id", "date_joined", "last_login", "username", "email"]
    extra_action_permissions = {
        "toggle_active": "accounts.change_user",
        "assign_roles": "auth.change_group",
    }

    def get_queryset(self):
        return get_admin_users_queryset(
            role=self.request.query_params.get("role"),
            is_active=self.request.query_params.get("is_active"),
        )

    def perform_destroy(self, instance):
        if instance == self.request.user:
            raise PermissionDenied("نمی‌توانید حساب خودتان را حذف کنید.")
        if instance.is_superuser and not self.request.user.is_superuser:
            raise PermissionDenied("حذف سوپرادمین فقط توسط سوپرادمین مجاز است.")
        super().perform_destroy(instance)

    @action(detail=True, methods=["post"], url_path="toggle-active")
    def toggle_active(self, request, id=None):
        target = self.get_object()
        if target == request.user:
            raise PermissionDenied("نمی‌توانید حساب خودتان را غیرفعال کنید.")
        if target.is_superuser and not request.user.is_superuser:
            raise PermissionDenied("تغییر وضعیت سوپرادمین فقط توسط سوپرادمین مجاز است.")
        toggle_user_active(target)
        self._log(request, AdminAuditLog.ACTION_UPDATE, target)
        return Response(self.get_serializer(target).data)

    @action(detail=True, methods=["post"], url_path="assign-roles")
    def assign_roles(self, request, id=None):
        if not request.user.is_superuser:
            raise PermissionDenied("تعیین سطح دسترسی فقط توسط سوپرادمین انجام می‌شود.")
        target = self.get_object()
        role_ids = request.data.get("role_ids", [])
        if not isinstance(role_ids, list):
            return Response(
                {"role_ids": "باید لیستی از آیدی نقش‌ها باشد."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        assign_user_roles(target, role_ids)
        self._log(request, AdminAuditLog.ACTION_UPDATE, target)
        return Response(self.get_serializer(target).data)
