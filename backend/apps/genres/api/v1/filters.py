import django_filters as filters

from apps.genres.models import Genre


class GenreFilter(filters.FilterSet):
    is_active = filters.BooleanFilter(field_name="is_active")

    class Meta:
        model = Genre
        fields = ["is_active"]
