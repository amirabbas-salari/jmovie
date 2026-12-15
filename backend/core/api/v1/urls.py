from django.urls import path

from core.api.v1.views import SupportMessageCreateView

urlpatterns = [
    path("messages/", SupportMessageCreateView.as_view(), name="support-messages"),
]
