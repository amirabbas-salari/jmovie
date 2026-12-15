from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from apps.adminAPI.api.v1.views.base import AdminModelViewSet
from apps.people.api.v1.filters import PersonFilter
from apps.people.api.v1.serializers import AdminPersonListSerializer, AdminPersonSerializer
from apps.people.models import Person
from apps.people.selectors import get_admin_people_queryset


class AdminPersonViewSet(AdminModelViewSet):
    queryset = Person.objects.all().order_by("-popularity", "name")
    serializer_class = AdminPersonSerializer
    list_serializer_class = AdminPersonListSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = PersonFilter
    search_fields = ["name", "original_name", "tmdb_id", "slug"]
    ordering_fields = ["id", "name", "popularity", "birth_date", "created_at"]

    def get_queryset(self):
        return get_admin_people_queryset()
