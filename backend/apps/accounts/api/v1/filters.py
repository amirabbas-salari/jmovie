import django_filters as filters
from django.contrib.auth import get_user_model

User = get_user_model()


class AdminUserFilter(filters.FilterSet):
    is_active = filters.BooleanFilter(field_name="is_active")
    is_vip = filters.BooleanFilter(field_name="is_vip")
    is_staff = filters.BooleanFilter(field_name="is_staff")

    class Meta:
        model = User
        fields = ["is_active", "is_vip", "is_staff"]
