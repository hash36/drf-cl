import os

from .base import *  # noqa: F403

DEBUG = False

if SECRET_KEY in ("", "django-insecure-change-me-in-production"):  # noqa: F405
    raise RuntimeError("DJANGO_SECRET_KEY must be set in production")

allowed_hosts = os.environ.get("DJANGO_ALLOWED_HOSTS", "")
if not allowed_hosts.strip():
    raise RuntimeError("DJANGO_ALLOWED_HOSTS must be set in production")
ALLOWED_HOSTS = [h.strip() for h in allowed_hosts.split(",") if h.strip()]
