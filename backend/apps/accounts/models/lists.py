from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import models

from apps.movies.models import Movie
from apps.series.models import Episode, Series
from core.models import TimeStampedModel


class UserList(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lists",
    )
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)

    class Meta:
        unique_together = ("user", "title")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.user})"


class UserListItem(TimeStampedModel):
    ALLOWED_MODELS = ("movie", "series", "episode")

    user_list = models.ForeignKey(
        UserList,
        on_delete=models.CASCADE,
        related_name="items",
    )
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user_list", "content_type", "object_id")
        ordering = ["-added_at"]

    def clean(self):
        if self.content_type_id and self.content_type.model not in self.ALLOWED_MODELS:
            raise ValidationError({"content_type": "نوع محتوا مجاز نیست."})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Item in {self.user_list.title}"


class BaseUserStatus(TimeStampedModel):
    STATUS_WATCHED = "watched"
    STATUS_FAVORITE = "favorite"
    STATUS_WATCH_LATER = "watch_later"

    STATUS_CHOICES = (
        (STATUS_WATCHED, "Watched"),
        (STATUS_FAVORITE, "Favorite"),
        (STATUS_WATCH_LATER, "Watch Later"),
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class MovieUserStatus(BaseUserStatus):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="movie_statuses",
    )
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="user_statuses",
    )

    class Meta:
        unique_together = ("user", "movie", "status")
        indexes = [models.Index(fields=["user", "status"])]

    def __str__(self):
        return f"{self.user} - {self.movie} ({self.status})"


class SeriesUserStatus(BaseUserStatus):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="series_statuses",
    )
    series = models.ForeignKey(
        Series,
        on_delete=models.CASCADE,
        related_name="user_statuses",
    )

    class Meta:
        unique_together = ("user", "series", "status")
        indexes = [models.Index(fields=["user", "status"])]

    def __str__(self):
        return f"{self.user} - {self.series} ({self.status})"


class EpisodeWatchStatus(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="watched_episodes",
    )
    episode = models.ForeignKey(
        Episode,
        on_delete=models.CASCADE,
        related_name="watched_by_users",
    )
    watched_at = models.DateTimeField(auto_now=True)
    is_watched = models.BooleanField(default=True)

    class Meta:
        unique_together = ("user", "episode")
        indexes = [models.Index(fields=["user"])]

    def __str__(self):
        return f"{self.user} watched {self.episode}"
