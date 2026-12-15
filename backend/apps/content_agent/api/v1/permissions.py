from rest_framework import permissions


class AgentWritePermission(permissions.BasePermission):
    """اجرا/تأیید/رد ایجنت: مجوز اختصاصی content_agent.add_agentrun لازم است."""

    message = "برای کار با ایجنت محتوا مجوز «content_agent.add_agentrun» لازم است."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and (user.is_staff or user.is_superuser)):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(user.is_superuser or user.has_perm("content_agent.add_agentrun"))
