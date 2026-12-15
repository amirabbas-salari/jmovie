import django_filters as filters

from apps.comments.models import Comment


class CommentFilter(filters.FilterSet):
    is_approved = filters.BooleanFilter(field_name="is_approved")
    is_active = filters.BooleanFilter(field_name="is_active")

    class Meta:
        model = Comment
        fields = ["is_approved", "is_active"]
