from django.apps import AppConfig


class SeriesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.series"
    label = "series"
    verbose_name = "سریال‌ها"

    def ready(self):
        from apps.series import signals  # noqa: F401
