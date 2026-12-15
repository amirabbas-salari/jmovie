from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.series.models import Series
from core.utils import invalidate_series_detail_cache


@receiver([post_save, post_delete], sender=Series)
def invalidate_series_cache(sender, instance, **kwargs):
    invalidate_series_detail_cache(instance.slug)
