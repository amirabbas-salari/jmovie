import os

from .base import *  # noqa: F401, F403

DEBUG = True
SECRET_KEY = os.getenv(
    "SECRET_KEY", "django-insecure-qcb*(ym905qto=h!t^ka3gjzxtzots4cylzx3^l2r12h_d=ld#"
)
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_HSTS_SECONDS = 0
SECURE_SSL_REDIRECT = False
