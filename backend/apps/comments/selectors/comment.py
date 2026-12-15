from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.prefetch import GenericPrefetch
from django.db.models import Q
from rest_framework.exceptions import ValidationError

from apps.comments.models import Comment
from apps.movies.models import Movie
from apps.series.models import Episode, Series


def get_public_comments_queryset(*, user=None, content_type=None, object_id=None):
    queryset = Comment.objects.select_related("user").prefetch_related("replies__user")
    visible = Q(is_active=True, is_approved=True)
    if user is not None and user.is_authenticated:
        visible |= Q(user=user)
    queryset = queryset.filter(visible)

    if content_type and object_id:
        try:
            ct = ContentType.objects.get(model=content_type)
        except ContentType.DoesNotExist:
            raise ValidationError("Invalid content_type")
        queryset = queryset.filter(content_type=ct, object_id=object_id)

    return queryset


def get_admin_comments_queryset(*, status_param=None):
    qs = (
        Comment.objects.select_related("user", "content_type")
        .prefetch_related(
            GenericPrefetch(
                "content_object",
                [
                    Movie.objects.only("id", "title"),
                    Series.objects.only("id", "title"),
                    Episode.objects.select_related("season__series").only(
                        "id",
                        "title",
                        "episode_number",
                        "season__season_number",
                        "season__series__title",
                    ),
                ],
            )
        )
        .order_by("-created_at")
    )
    if status_param == "pending":
        qs = qs.filter(is_approved=False, is_active=True)
    elif status_param == "approved":
        qs = qs.filter(is_approved=True)
    elif status_param == "inactive":
        qs = qs.filter(is_active=False)
    return qs
