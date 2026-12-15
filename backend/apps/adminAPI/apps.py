from django.apps import AppConfig


class AdminApiConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.adminAPI"
    label = "adminAPI"
    verbose_name = "پنل مدیریت"
