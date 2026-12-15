import re
from urllib.parse import urlparse

from django.core import validators
from django.core.exceptions import ValidationError
from django.utils.deconstruct import deconstructible


@deconstructible
class PhoneValidator(validators.RegexValidator):
    regex = r"^09\d{9}$"
    message = (
        'Enter a valid mobile number. This value may contain numbers only, '
        'and must be exactly 11 digits starting with "09"'
    )
    flags = 0


phone_validator = PhoneValidator()

IMDB_ID_RE = re.compile(r"^tt\d{5,12}$", re.IGNORECASE)


def normalize_imdb_id(value):
    cleaned = (value or "").strip().lower()
    if not cleaned:
        raise ValidationError("شناسه‌ی IMDb نمی‌تواند خالی باشد.")
    if cleaned.isdigit():
        cleaned = f"tt{cleaned}"
    if not IMDB_ID_RE.match(cleaned):
        raise ValidationError("فرمت شناسه‌ی IMDb معتبر نیست (مثال: tt0816692).")
    return cleaned


def validate_safe_external_url(value):
    if not value:
        return value
    parsed = urlparse(str(value).strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValidationError("آدرس URL باید با http:// یا https:// شروع شود.")
    return str(value).strip()
