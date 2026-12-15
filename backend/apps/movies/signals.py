from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.movies.models import Movie
from core.utils import invalidate_movie_detail_cache


@receiver([post_save, post_delete], sender=Movie)
def invalidate_movie_cache(sender, instance, **kwargs):
    invalidate_movie_detail_cache(instance.slug)
