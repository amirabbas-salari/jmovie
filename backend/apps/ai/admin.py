from django.contrib import admin

from apps.ai.models import AIConversation, AIMessage, MovieRequest


@admin.register(MovieRequest)
class MovieRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "media_type", "year", "status", "created_at")
    list_filter = ("media_type", "status")
    search_fields = ("title", "imdb_id")


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "session_id", "title", "updated_at")


@admin.register(AIMessage)
class AIMessageAdmin(admin.ModelAdmin):
    list_display = ("id", "conversation", "role", "created_at")
    list_filter = ("role",)
