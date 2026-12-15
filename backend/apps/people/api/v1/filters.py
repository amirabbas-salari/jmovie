import django_filters as filters

from apps.people.models import Person


class PersonFilter(filters.FilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = Person
        fields = ["name"]
