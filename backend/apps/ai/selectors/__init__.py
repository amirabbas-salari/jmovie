from apps.ai.models import AIConversation, MovieRequest


def get_movie_requests_queryset(*, status=None, media_type=None):
    qs = MovieRequest.objects.select_related("requested_by").order_by("-created_at")
    if status:
        qs = qs.filter(status=status)
    if media_type:
        qs = qs.filter(media_type=media_type)
    return qs


def get_conversation_by_id(conversation_id: int):
    return AIConversation.objects.get(id=conversation_id)
