import django_filters as filters

from apps.content_agent.models import AgentImportedItem


class AgentDraftFilter(filters.FilterSet):
    status = filters.CharFilter(field_name="status")
    media_type = filters.CharFilter(field_name="media_type")

    class Meta:
        model = AgentImportedItem
        fields = ["status", "media_type"]
