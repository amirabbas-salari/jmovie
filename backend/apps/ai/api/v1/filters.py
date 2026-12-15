import django_filters as filters

from apps.ai.models import MovieRequest


class MovieRequestFilter(filters.FilterSet):
    status = filters.CharFilter(field_name="status")
    media_type = filters.CharFilter(field_name="media_type")

    class Meta:
        model = MovieRequest
        fields = ["status", "media_type"]
