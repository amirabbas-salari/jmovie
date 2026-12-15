import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.genres.models import Genre
from core.validators import phone_validator


def user_avatar_upload_path(instance, filename):
    ext = filename.split(".")[-1].lower()
    new_filename = f"{uuid.uuid4().hex}.{ext}"
    return f"users/avatars/{instance.username or 'tmp'}/{new_filename}"


class User(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(
        max_length=15,
        validators=[phone_validator],
        null=True,
        blank=True,
    )
    avatar = models.ImageField(
        upload_to=user_avatar_upload_path,
        blank=True,
        null=True,
        default="users/avatars/default.png",
    )
    is_vip = models.BooleanField(default=False)
    favorite_genres = models.ManyToManyField(
        Genre,
        blank=True,
        related_name="users",
    )

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.__class__.objects.normalize_email(self.email).lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username
