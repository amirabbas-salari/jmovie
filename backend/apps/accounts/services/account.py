from django.contrib.auth.models import Group
from django.db import transaction
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import MovieUserStatus, SeriesUserStatus
from apps.accounts.selectors import LIST_STATUS_MAP
from core.exceptions import DomainValidationError, NotFoundError


def _status_models(media_type):
    from apps.movies.models import Movie
    from apps.series.models import Series

    if media_type == "movie":
        return MovieUserStatus, Movie, "movie"
    if media_type == "series":
        return SeriesUserStatus, Series, "series"
    raise DomainValidationError(
        "نوع مدیا باید movie یا series باشد.",
        extra={"media_type": "نوع مدیا باید movie یا series باشد."},
    )


@transaction.atomic
def toggle_my_list_item(*, user, media_type, list_name, media_id):
    if list_name not in LIST_STATUS_MAP:
        raise DomainValidationError(
            "لیست باید favorite، watchlist یا watched باشد.",
            extra={"list": "لیست باید favorite، watchlist یا watched باشد."},
        )
    if media_id is None:
        raise DomainValidationError(
            "شناسه‌ی مدیا الزامی است.",
            extra={"media_id": "شناسه‌ی مدیا الزامی است."},
        )

    status_model, media_model, fk_field = _status_models(media_type)
    media_obj = media_model.objects.filter(pk=media_id).first()
    if media_obj is None:
        raise NotFoundError("مدیای مورد نظر پیدا نشد.")

    status_value = LIST_STATUS_MAP[list_name]

    existing = status_model.objects.filter(
        user=user, status=status_value, **{fk_field: media_obj}
    ).first()
    if existing is not None:
        existing.delete()
        active = False
    else:
        status_model.objects.create(user=user, status=status_value, **{fk_field: media_obj})
        active = True

    return {
        "media_type": media_type,
        "media_id": media_obj.pk,
        "list": list_name,
        "active": active,
    }


def blacklist_refresh_token(refresh_token: str) -> None:
    if not refresh_token:
        raise DomainValidationError(
            "توکن refresh الزامی است.",
            extra={"refresh": "توکن refresh الزامی است."},
        )
    try:
        token = RefreshToken(refresh_token)
        token.blacklist()
    except TokenError:
        raise DomainValidationError(
            "توکن refresh نامعتبر یا منقضی شده است.",
            extra={"refresh": "توکن refresh نامعتبر یا منقضی شده است."},
        )


@transaction.atomic
def toggle_user_active(target_user):
    target_user.is_active = not target_user.is_active
    target_user.save(update_fields=["is_active"])
    return target_user


@transaction.atomic
def assign_user_roles(target_user, role_ids):
    target_user.groups.set(Group.objects.filter(id__in=role_ids))
    if not target_user.is_superuser:
        target_user.is_staff = True
        target_user.save(update_fields=["is_staff"])
    return target_user
