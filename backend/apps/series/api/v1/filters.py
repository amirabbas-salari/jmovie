import django_filters as filters
from django.db.models import Q

from apps.series.models import Series, SeriesCast


class SeriesFilter(filters.FilterSet):
    query = filters.CharFilter(method="filter_query")
    genre = filters.CharFilter(field_name="genres__slug", lookup_expr="iexact")
    genre__in = filters.BaseInFilter(field_name="genres__slug", lookup_expr="in")
    year = filters.NumberFilter(field_name="start_date", lookup_expr="year")
    min_year = filters.NumberFilter(field_name="start_date", lookup_expr="year__gte")
    max_year = filters.NumberFilter(field_name="start_date", lookup_expr="year__lte")
    min_rating = filters.NumberFilter(field_name="imdb_rating", lookup_expr="gte")
    max_rating = filters.NumberFilter(field_name="imdb_rating", lookup_expr="lte")
    director = filters.NumberFilter(method="filter_director")
    director_name = filters.CharFilter(method="filter_director_name")
    actor = filters.NumberFilter(method="filter_actor")
    actor_name = filters.CharFilter(method="filter_actor_name")

    class Meta:
        model = Series
        fields = [
            "query", "genre", "genre__in", "year",
            "min_year", "max_year", "min_rating", "max_rating",
            "actor", "actor_name", "director", "director_name",
        ]

    def filter_query(self, queryset, name, value):
        return queryset.filter(
            Q(title__icontains=value) | Q(original_title__icontains=value)
        ).distinct()

    def filter_actor_name(self, queryset, name, value):
        return queryset.filter(
            cast__person__name__icontains=value,
            cast__role=SeriesCast.ROLE_ACTOR,
        ).distinct()

    def filter_director_name(self, queryset, name, value):
        return queryset.filter(
            cast__person__name__icontains=value,
            cast__role=SeriesCast.ROLE_DIRECTOR,
        ).distinct()

    def filter_director(self, queryset, name, value):
        return queryset.filter(
            cast__person_id=value,
            cast__role=SeriesCast.ROLE_DIRECTOR,
        ).distinct()

    def filter_actor(self, queryset, name, value):
        return queryset.filter(
            cast__person_id=value,
            cast__role=SeriesCast.ROLE_ACTOR,
        ).distinct()
