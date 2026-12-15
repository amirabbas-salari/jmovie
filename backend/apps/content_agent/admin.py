from django.contrib import admin

from apps.content_agent.models import AgentImportedItem, AgentRun, AgentSettings


@admin.register(AgentSettings)
class AgentSettingsAdmin(admin.ModelAdmin):
    list_display = ("id", "max_items_per_run", "min_rating", "fetch_downloads", "updated_at")


@admin.register(AgentRun)
class AgentRunAdmin(admin.ModelAdmin):
    list_display = ("id", "trigger_type", "status", "created_movies", "created_series", "started_at")
    list_filter = ("trigger_type", "status")


@admin.register(AgentImportedItem)
class AgentImportedItemAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "media_type", "tmdb_id", "status", "created_at")
    list_filter = ("media_type", "status")
    search_fields = ("title", "original_title", "imdb_id")
