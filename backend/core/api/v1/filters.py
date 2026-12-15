import django_filters as filters

from core.models import SupportMessage


class SupportMessageFilter(filters.FilterSet):
    category = filters.CharFilter(field_name="category")
    is_read = filters.BooleanFilter(field_name="is_read")

    class Meta:
        model = SupportMessage
        fields = ["category", "is_read"]
