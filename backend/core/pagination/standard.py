from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """صفحه‌بندی پیش‌فرض API عمومی با سقف امن ۱۰۰ آیتم."""

    page_size = 24
    page_size_query_param = "page_size"
    max_page_size = 100


class AdminResultsSetPagination(PageNumberPagination):
    """صفحه‌بندی استاندارد پنل مدیریت."""

    page_size = 24
    page_size_query_param = "page_size"
    max_page_size = 100


AdminPageNumberPagination = AdminResultsSetPagination


class LargeResultsSetPagination(PageNumberPagination):
    page_size = 50
    page_size_query_param = "page_size"
    max_page_size = 200
