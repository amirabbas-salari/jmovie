from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.db.models import Sum

from apps.adminAPI.models import AdminAuditLog
from apps.ai.models import MovieRequest
from apps.collection.models import Collection
from apps.comments.models import Comment
from apps.downloads.models import Download
from apps.genres.models import Genre
from apps.movies.models import Movie
from apps.people.models import Person
from apps.series.models import Episode, Series
from core.models import SupportMessage

User = get_user_model()

ADMIN_PERMISSION_APPS = [
    "movies",
    "series",
    "genres",
    "people",
    "collection",
    "downloads",
    "comments",
    "accounts",
    "adminAPI",
    "content_agent",
    "core",
    "ai",
]


def get_permission_catalog():
    return (
        Permission.objects.select_related("content_type")
        .filter(content_type__app_label__in=ADMIN_PERMISSION_APPS)
        .order_by("content_type__app_label", "content_type__model", "codename")
    )


def get_roles_queryset():
    return Group.objects.prefetch_related("permissions__content_type", "user_set").order_by("name")


def get_audit_logs_queryset():
    return AdminAuditLog.objects.select_related("user").order_by("-created_at")


def get_dashboard_stats():
    return {
        "movies": Movie.objects.count(),
        "series": Series.objects.count(),
        "episodes": Episode.objects.count(),
        "people": Person.objects.count(),
        "genres": Genre.objects.count(),
        "collections": Collection.objects.count(),
        "downloads": Download.objects.filter(is_active=True).count(),
        "users": User.objects.count(),
        "staff_users": User.objects.filter(is_staff=True).count(),
        "vip_users": User.objects.filter(is_vip=True).count(),
        "comments_total": Comment.objects.count(),
        "comments_pending": Comment.objects.filter(is_approved=False, is_active=True).count(),
        "support_pending": SupportMessage.objects.filter(is_read=False).count(),
        "movie_requests_pending": MovieRequest.objects.filter(status="pending").count(),
        "total_views": (Movie.objects.aggregate(v=Sum("views"))["v"] or 0)
        + (Series.objects.aggregate(v=Sum("views"))["v"] or 0),
    }
