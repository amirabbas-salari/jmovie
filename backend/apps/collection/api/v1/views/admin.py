from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from apps.adminAPI.api.v1.views.base import AdminModelViewSet
from apps.collection.api.v1.filters import CollectionFilter
from apps.collection.api.v1.serializers import (
    AdminCollectionItemSerializer,
    AdminCollectionListSerializer,
    AdminCollectionSerializer,
)
from apps.collection.models import Collection, CollectionItem
from apps.collection.selectors import (
    get_admin_collection_items_queryset,
    get_admin_collections_queryset,
)


class AdminCollectionViewSet(AdminModelViewSet):
    queryset = Collection.objects.all().order_by("order", "title")
    serializer_class = AdminCollectionSerializer
    list_serializer_class = AdminCollectionListSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = CollectionFilter
    search_fields = ["title", "slug"]
    ordering_fields = ["id", "title", "order", "created_at"]

    def get_queryset(self):
        return get_admin_collections_queryset(for_detail=self.action == "retrieve")


class AdminCollectionItemViewSet(AdminModelViewSet):
    queryset = CollectionItem.objects.select_related("collection", "content_type").order_by(
        "order", "id"
    )
    serializer_class = AdminCollectionItemSerializer
    ordering_fields = ["id", "order"]

    def get_queryset(self):
        return get_admin_collection_items_queryset(
            collection_id=self.request.query_params.get("collection")
        )
