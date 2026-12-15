from django.apps import AppConfig


class MoviesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.movies"
    label = "movies"
    verbose_name = "فیلم‌ها"

    def ready(self):
        from apps.movies import signals  # noqa: F401
