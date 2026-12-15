import django_filters as filters

from apps.collection.models import Collection


class CollectionFilter(filters.FilterSet):
    is_active = filters.BooleanFilter(field_name="is_active")

    class Meta:
        model = Collection
        fields = ["is_active"]
