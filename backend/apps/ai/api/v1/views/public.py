import logging
from uuid import uuid4

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.ai.models import AIConversation, AIMessage
from apps.ai.services import JMovieAgent

logger = logging.getLogger(__name__)

MAX_MESSAGE_LENGTH = 2000


@extend_schema(
    tags=["AI"],
    summary="Chat with JMovie AI assistant",
    request=OpenApiTypes.OBJECT,
    responses={200: OpenApiTypes.OBJECT},
)
class AIChatView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ai_chat"

    def post(self, request):
        message = request.data.get("message", "").strip()
        conversation_id = request.data.get("conversation_id")
        session_id = request.data.get("session_id")

        if not message:
            return Response({"detail": "Message is required."}, status=status.HTTP_400_BAD_REQUEST)

        if len(message) > MAX_MESSAGE_LENGTH:
            return Response(
                {"detail": f"Message must be at most {MAX_MESSAGE_LENGTH} characters."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            is_authenticated = bool(request.user and request.user.is_authenticated)

            if conversation_id:
                try:
                    conversation = AIConversation.objects.get(id=conversation_id)
                except AIConversation.DoesNotExist:
                    return Response(
                        {"detail": "Conversation not found."}, status=status.HTTP_404_NOT_FOUND
                    )

                if is_authenticated:
                    if conversation.user_id != request.user.id:
                        return Response(
                            {"detail": "You do not have access to this conversation."},
                            status=status.HTTP_403_FORBIDDEN,
                        )
                else:
                    if not session_id or conversation.session_id != session_id:
                        return Response(
                            {"detail": "You do not have access to this conversation."},
                            status=status.HTTP_403_FORBIDDEN,
                        )
            else:
                if is_authenticated:
                    conversation = AIConversation.objects.create(user=request.user)
                else:
                    session_id = session_id or str(uuid4())
                    conversation = AIConversation.objects.create(session_id=session_id)

            history_messages = conversation.messages.filter(
                role__in=["user", "assistant"]
            ).order_by("created_at")

            history = [{"role": msg.role, "content": msg.content} for msg in history_messages]

            AIMessage.objects.create(conversation=conversation, role="user", content=message)

            agent = JMovieAgent()
            result = agent.run(user_message=message, history=history, user=request.user)

            if isinstance(result, str):
                response_data = {
                    "type": "text",
                    "message": result,
                    "items": [],
                    "request": None,
                }
            else:
                response_data = {
                    "type": result.get("type", "text"),
                    "message": result.get("message", ""),
                    "items": result.get("items", []),
                    "request": result.get("request"),
                }

            AIMessage.objects.create(
                conversation=conversation,
                role="assistant",
                content=response_data["message"],
            )

            return Response(
                {
                    "conversation_id": conversation.id,
                    "session_id": conversation.session_id,
                    **response_data,
                },
                status=status.HTTP_200_OK,
            )

        except Exception:
            logger.exception("AI chat failed")
            return Response(
                {"detail": "AI service is currently unavailable."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
