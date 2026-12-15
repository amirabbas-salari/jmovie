from django.db import transaction

from apps.comments.models import Comment


@transaction.atomic
def approve_comment(comment: Comment) -> Comment:
    comment.is_approved = True
    comment.is_active = True
    comment.save(update_fields=["is_approved", "is_active", "updated_at"])
    return comment


@transaction.atomic
def reject_comment(comment: Comment) -> Comment:
    comment.is_approved = False
    comment.is_active = False
    comment.save(update_fields=["is_approved", "is_active", "updated_at"])
    return comment


@transaction.atomic
def bulk_moderate_comments(ids, *, action: str) -> int:
    qs = Comment.objects.filter(id__in=ids)
    if action == "approve":
        return qs.update(is_approved=True, is_active=True)
    return qs.update(is_approved=False, is_active=False)
