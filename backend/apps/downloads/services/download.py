from django.contrib.contenttypes.models import ContentType
from django.db import transaction

from apps.downloads.models import Download
from apps.downloads.selectors import get_orphan_downloads_queryset


@transaction.atomic
def delete_downloads_by_url(url: str):
    """حذف همه‌ی لینک‌هایی که دقیقاً یک آدرس مشخص دارند."""
    matches = list(Download.objects.filter(url=url).order_by("id"))
    if matches:
        Download.objects.filter(id__in=[m.id for m in matches]).delete()
    return matches


@transaction.atomic
def purge_orphan_downloads():
    """حذف همه‌ی لینک‌های یتیم که هدفشان حذف شده است."""
    orphans = list(get_orphan_downloads_queryset().order_by("id"))
    if orphans:
        Download.objects.filter(id__in=[o.id for o in orphans]).delete()
    return orphans


def sync_downloads_for_target(model, obj_id, items):
    """جایگزینی کامل دانلودهای یک هدف (برای ایمپورت JSON)."""
    ct = ContentType.objects.get_for_model(model)
    Download.objects.filter(content_type=ct, object_id=obj_id).delete()
    rows = []
    for item in items or []:
        url = (item.get("url") or "").strip()
        if not url:
            continue
        rows.append(
            Download(
                content_type=ct,
                object_id=obj_id,
                title=item.get("title") or "",
                quality=item.get("quality") or "720p",
                language=item.get("language") or "original",
                subtitle=bool(item.get("subtitle", False)),
                size=item.get("size") or "",
                url=url,
                is_vip=bool(item.get("is_vip", False)),
                is_active=bool(item.get("is_active", True)),
            )
        )
    if rows:
        Download.objects.bulk_create(rows)
