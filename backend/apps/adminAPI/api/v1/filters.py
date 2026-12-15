import django_filters as filters

from apps.adminAPI.models import AdminAuditLog


class AdminAuditLogFilter(filters.FilterSet):
    action = filters.CharFilter(field_name="action")
    model_label = filters.CharFilter(field_name="model_label")

    class Meta:
        model = AdminAuditLog
        fields = ["action", "model_label"]
