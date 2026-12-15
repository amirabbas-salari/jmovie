from apps.adminAPI.models import AdminAuditLog
from core.utils import get_client_ip


def record_audit_log(*, user, action: str, instance, changes=None, ip_address=None):
    try:
        AdminAuditLog.objects.create(
            user=user if (user and user.is_authenticated) else None,
            username=getattr(user, "username", ""),
            action=action,
            model_label=instance._meta.label_lower,
            object_id=str(instance.pk),
            object_repr=str(instance)[:255],
            changes=changes or {},
            ip_address=ip_address,
        )
    except Exception:
        pass


def extract_request_changes(request) -> dict:
    changes = {}
    for key, value in request.data.items():
        if hasattr(value, "name"):
            continue
        changes[key] = str(value)[:500]
    return changes


def bulk_record_deletes(*, user, model_label: str, rows, ip_address=None):
    if not rows:
        return
    try:
        AdminAuditLog.objects.bulk_create(
            [
                AdminAuditLog(
                    user=user if (user and user.is_authenticated) else None,
                    username=getattr(user, "username", ""),
                    action=AdminAuditLog.ACTION_DELETE,
                    model_label=model_label,
                    object_id=str(obj_id),
                    object_repr=str(title)[:255],
                    changes={},
                    ip_address=ip_address,
                )
                for obj_id, title in rows
            ],
            batch_size=500,
        )
    except Exception:
        pass


__all__ = [
    "bulk_record_deletes",
    "extract_request_changes",
    "get_client_ip",
    "record_audit_log",
]
