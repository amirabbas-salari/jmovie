from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from rest_framework import permissions
from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.people.api.v1.serializers import PersonListSerializer, PersonSerializer
from apps.people.selectors import get_public_people_queryset


@method_decorator(cache_page(60 * 2), name="list")
class PersonViewSet(ReadOnlyModelViewSet):
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        return get_public_people_queryset(for_detail=self.action != "list")

    def get_serializer_class(self):
        return PersonListSerializer if self.action == "list" else PersonSerializer
