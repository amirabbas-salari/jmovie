from .base import *  # noqa: F401, F403

DEBUG = True
SECRET_KEY = "test-secret-key-for-automated-suite-only"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    }
}

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_HSTS_SECONDS = 0
SECURE_SSL_REDIRECT = False

for _throttle_scope in list(REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"].keys()):  # noqa: F405
    if _throttle_scope not in ("login", "register", "comments", "support", "ai_chat"):
        REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"][_throttle_scope] = "100000/min"  # noqa: F405
