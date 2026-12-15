from django.urls import path

from apps.ai.api.v1.views import AIChatView

urlpatterns = [
    path("chat/", AIChatView.as_view(), name="ai-chat"),
]
