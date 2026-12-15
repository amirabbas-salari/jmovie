from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from rest_framework import generics
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from apps.collection.api.v1.serializers import (
    CollectionDetailSerializer,
    CollectionListSerializer,
)
from apps.collection.selectors import (
    get_public_collections_queryset,
    prefetch_collection_preview_genres,
)


@method_decorator(cache_page(60 * 2), name="get")
class CollectionListView(generics.ListAPIView):
    serializer_class = CollectionListSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title"]
    ordering_fields = ["title", "items_count", "id"]
    queryset = get_public_collections_queryset(active_only=True)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        objects = page if page is not None else queryset
        prefetch_collection_preview_genres(objects)
        serializer = self.get_serializer(objects, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)


@method_decorator(cache_page(60 * 2), name="get")
class CollectionDetailView(generics.RetrieveAPIView):
    serializer_class = CollectionDetailSerializer
    lookup_field = "slug"
    queryset = get_public_collections_queryset(active_only=True)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        prefetch_collection_preview_genres([instance])
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
