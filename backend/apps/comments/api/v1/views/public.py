from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema
from rest_framework import filters, permissions, viewsets
from rest_framework.throttling import ScopedRateThrottle

from apps.comments.api.v1.permissions import IsOwner
from apps.comments.api.v1.serializers import CommentCreateSerializer, CommentSerializer
from apps.comments.selectors import get_public_comments_queryset


@extend_schema(
    parameters=[
        OpenApiParameter(
            name="content_type",
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description="Model name (e.g. movie, series, episode)",
        ),
        OpenApiParameter(
            name="object_id",
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            description="ID of the target object",
        ),
    ]
)
class CommentViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwner]
    filter_backends = [filters.OrderingFilter]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "create":
            return CommentCreateSerializer
        return CommentSerializer

    def get_throttles(self):
        if self.action == "create":
            throttle = ScopedRateThrottle()
            throttle.scope = "comments"
            return [throttle]
        return []

    def get_queryset(self):
        return get_public_comments_queryset(
            user=self.request.user,
            content_type=self.request.query_params.get("content_type"),
            object_id=self.request.query_params.get("object_id"),
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
