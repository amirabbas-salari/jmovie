from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsOwner(BasePermission):
    """دسترسی فقط برای مالک رکورد (فیلد user)."""

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user


class IsOwnerOrReadOnly(BasePermission):
    """خواندن عمومی فقط اگر is_public=True یا مالک باشد؛ نوشتن فقط مالک."""

    def has_object_permission(self, request, view, obj):
        is_owner = obj.user == request.user
        if request.method in SAFE_METHODS:
            return getattr(obj, "is_public", False) or is_owner
        return is_owner


class IsListItemOwner(BasePermission):
    """مالکیت از طریق user_list.user بررسی می‌شود."""

    def has_object_permission(self, request, view, obj):
        return obj.user_list.user == request.user


class IsVIPUser(BasePermission):
    """دسترسی فقط برای کاربران VIP."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "is_vip", False)
        )


class IsSuperAdmin(BasePermission):
    """فقط سوپرادمین — برای مدیریت نقش‌ها و سطوح دسترسی."""

    message = "فقط سوپرادمین به این بخش دسترسی دارد."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_superuser)


class IsStaffMember(BasePermission):
    """حداقل شرط ورود به پنل: کاربر staff یا سوپرادمین باشد."""

    message = "دسترسی به پنل مدیریت ندارید."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (user.is_staff or user.is_superuser)
        )


ACTION_PERMISSION_VERBS = {
    "list": "view",
    "retrieve": "view",
    "create": "add",
    "update": "change",
    "partial_update": "change",
    "destroy": "delete",
}


class HasModelPermission(BasePermission):
    """مجوز ریزدانه بر اساس مدلِ ویوست و اکشن جاری."""

    message = "شما مجوز انجام این عملیات را ندارید."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.is_superuser:
            return True
        if not user.is_staff:
            return False

        required = self._required_permission(request, view)
        if required is None:
            return False
        return user.has_perm(required)

    @staticmethod
    def _required_permission(request, view):
        extra = getattr(view, "extra_action_permissions", {}) or {}
        action = getattr(view, "action", None)
        if action in extra:
            return extra[action]

        verb = ACTION_PERMISSION_VERBS.get(action)
        model = None
        queryset = getattr(view, "queryset", None)
        if queryset is not None:
            model = queryset.model
        if model is None:
            serializer_class = getattr(view, "serializer_class", None)
            if serializer_class is not None:
                model = serializer_class.Meta.model
        if verb is None or model is None:
            return None
        meta = model._meta
        return f"{meta.app_label}.{verb}_{meta.model_name}"


def ensure_superuser_for_privilege_escalation(request, validated_data, instance=None):
    """جلوگیری از ارتقای سطح دسترسی یا VIP کردن توسط ادمین عادی."""
    user = request.user
    if user.is_superuser:
        return
    privileged_fields = {"is_staff", "is_superuser", "groups", "is_vip"}
    if privileged_fields & set(validated_data.keys()):
        raise PermissionDenied("تغییر سطح دسترسی فقط توسط سوپرادمین انجام می‌شود.")
    if instance is not None and instance.is_superuser:
        raise PermissionDenied("ویرایش حساب سوپرادمین فقط توسط خود سوپرادمین مجاز است.")


IsStaffAdmin = IsStaffMember
