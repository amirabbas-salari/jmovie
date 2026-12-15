import django_filters as filters

from apps.downloads.models import Download


class DownloadFilter(filters.FilterSet):
    quality = filters.CharFilter(field_name="quality", lookup_expr="iexact")
    is_vip = filters.BooleanFilter(field_name="is_vip")
    is_active = filters.BooleanFilter(field_name="is_active")

    class Meta:
        model = Download
        fields = ["quality", "is_vip", "is_active"]
