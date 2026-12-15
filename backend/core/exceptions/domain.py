from rest_framework import status


class ApplicationError(Exception):
    """پایه‌ی استثناهای دامنه‌ای اپلیکیشن — مستقل از لایه‌ی HTTP."""

    default_message = "خطایی در پردازش درخواست رخ داد."
    default_code = "application_error"
    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, message=None, *, code=None, extra=None, status_code=None):
        self.message = message or self.default_message
        self.code = code or self.default_code
        self.extra = extra or {}
        if status_code is not None:
            self.status_code = status_code
        super().__init__(self.message)


class DomainValidationError(ApplicationError):
    default_message = "اطلاعات واردشده معتبر نیست."
    default_code = "validation_error"
    status_code = status.HTTP_400_BAD_REQUEST


class NotFoundError(ApplicationError):
    default_message = "مورد درخواستی پیدا نشد."
    default_code = "not_found"
    status_code = status.HTTP_404_NOT_FOUND


class ConflictError(ApplicationError):
    default_message = "این مورد از قبل وجود دارد."
    default_code = "conflict"
    status_code = status.HTTP_409_CONFLICT


class PermissionDeniedError(ApplicationError):
    default_message = "شما مجوز انجام این عملیات را ندارید."
    default_code = "permission_denied"
    status_code = status.HTTP_403_FORBIDDEN


class ExternalServiceError(ApplicationError):
    default_message = "ارتباط با سرویس خارجی برقرار نشد."
    default_code = "external_service_error"
    status_code = status.HTTP_502_BAD_GATEWAY


class ServiceUnavailableError(ApplicationError):
    default_message = "این سرویس در حال حاضر در دسترس نیست."
    default_code = "service_unavailable"
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
