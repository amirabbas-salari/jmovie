import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from .domain import ApplicationError

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """هندلر یکپارچه‌ی خطاها برای همه‌ی پاسخ‌های API.

    قرارداد پاسخ خطاهای استاندارد DRF (مثل `detail` و خطاهای فیلدی) را
    حفظ می‌کند تا فرانت‌اند فعلی بی‌نقص کار کند، و در کنار آن برای خطاهای
    دامنه‌ای و خطاهای پیش‌بینی‌نشده پاسخ ساخت‌یافته همراه با `request_id`
    برمی‌گرداند.
    """
    request = context.get("request")
    request_id = getattr(request, "request_id", None) if request else None

    if isinstance(exc, ApplicationError):
        payload = {"detail": exc.message, "code": exc.code}
        if exc.extra:
            payload.update(exc.extra)
        if request_id:
            payload["request_id"] = request_id
        return Response(payload, status=exc.status_code)

    if isinstance(exc, DjangoValidationError):
        detail = exc.message_dict if hasattr(exc, "message_dict") else {"detail": exc.messages}
        if request_id and isinstance(detail, dict):
            detail.setdefault("request_id", request_id)
        return Response(detail, status=status.HTTP_400_BAD_REQUEST)

    response = drf_exception_handler(exc, context)
    if response is not None:
        if request_id and isinstance(response.data, dict):
            response.headers["X-Request-ID"] = request_id
        return response

    if not isinstance(exc, APIException):
        logger.exception("Unhandled API exception (request_id=%s)", request_id)

    return response
