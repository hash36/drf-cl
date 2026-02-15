from .base import *  # noqa: F403

DEBUG = True

# Convenient local defaults
if not ALLOWED_HOSTS:  # noqa: F405
    ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]

# Keep the generated dev secret key if one was already present
if SECRET_KEY == "django-insecure-change-me-in-production":  # noqa: F405
    SECRET_KEY = "django-insecure-dev-key"  # noqa: S105
