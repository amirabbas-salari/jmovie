import contextvars
import logging
import time
import uuid

_request_id_ctx = contextvars.ContextVar("request_id", default="-")


def get_current_request_id():
    return _request_id_ctx.get()


class RequestIDFilter(logging.Filter):
    """تزریق request_id جاری به همه‌ی لاگ‌های آن درخواست."""

    def filter(self, record):
        record.request_id = get_current_request_id()
        return True


class RequestIDMiddleware:
    """ایجاد/انتقال X-Request-ID برای ردیابی سرتاسری درخواست‌ها."""

    HEADER = "HTTP_X_REQUEST_ID"
    RESPONSE_HEADER = "X-Request-ID"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request_id = (request.META.get(self.HEADER) or "").strip() or uuid.uuid4().hex
        request.request_id = request_id
        token = _request_id_ctx.set(request_id)
        try:
            response = self.get_response(request)
        finally:
            _request_id_ctx.reset(token)
        response[self.RESPONSE_HEADER] = request_id
        return response


class RequestLoggingMiddleware:
    """ثبت خلاصه‌ی درخواست‌های API و زمان پاسخ‌دهی (بدون داده‌ی حساس)."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.logger = logging.getLogger("jmovie.http")

    def __call__(self, request):
        start = time.monotonic()
        response = self.get_response(request)
        duration_ms = round((time.monotonic() - start) * 1000, 1)
        if response.status_code >= 500:
            self.logger.error(
                "%s %s -> %s (%.1fms)",
                request.method,
                request.path,
                response.status_code,
                duration_ms,
            )
        elif response.status_code >= 400:
            self.logger.warning(
                "%s %s -> %s (%.1fms)",
                request.method,
                request.path,
                response.status_code,
                duration_ms,
            )
        return response
