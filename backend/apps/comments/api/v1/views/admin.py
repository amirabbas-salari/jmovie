from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.adminAPI.api.v1.views.base import AdminModelViewSet
from apps.adminAPI.models import AdminAuditLog
from apps.comments.api.v1.filters import CommentFilter
from apps.comments.api.v1.serializers import AdminCommentSerializer
from apps.comments.models import Comment
from apps.comments.selectors import get_admin_comments_queryset
from apps.comments.services import approve_comment, bulk_moderate_comments, reject_comment


class AdminCommentViewSet(AdminModelViewSet):
    queryset = Comment.objects.select_related("user", "content_type").order_by("-created_at")
    serializer_class = AdminCommentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = CommentFilter
    search_fields = ["text", "user__username"]
    ordering_fields = ["id", "created_at"]
    extra_action_permissions = {
        "approve": "comments.change_comment",
        "reject": "comments.change_comment",
        "bulk_moderate": "comments.change_comment",
    }

    def get_queryset(self):
        return get_admin_comments_queryset(status_param=self.request.query_params.get("status"))

    @action(detail=True, methods=["post"])
    def approve(self, request, id=None):
        comment = approve_comment(self.get_object())
        self._log(request, AdminAuditLog.ACTION_UPDATE, comment)
        return Response(self.get_serializer(comment).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, id=None):
        comment = reject_comment(self.get_object())
        self._log(request, AdminAuditLog.ACTION_UPDATE, comment)
        return Response(self.get_serializer(comment).data)

    @action(detail=False, methods=["post"], url_path="bulk-moderate")
    def bulk_moderate(self, request):
        ids = request.data.get("ids") or []
        act = request.data.get("action")
        if not isinstance(ids, list) or not ids or act not in ("approve", "reject"):
            return Response(
                {"detail": "فهرست ids و عملیات approve یا reject الزامی است."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        updated = bulk_moderate_comments(ids, action=act)
        return Response({"updated": updated, "action": act})
