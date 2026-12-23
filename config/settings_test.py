"""
Test-only settings.

Usage:
    python manage.py test --settings=config.settings_test

SQLite + in-memory cache + dummy channel layer -> no Postgres/Redis needed.
Secret key and DEBUG are forced safe values; DB hosts are irrelevant here.
"""

from .settings import *  # noqa: F401,F403

SECRET_KEY = "test-only-insecure-key"
DEBUG = False

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# In-memory cache: rate limiting (ws_ratelimit_guest_*) works per-test run.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "test-cache",
    }
}

# Dummy channel layer: group_send calls are no-ops (no Redis required).
CHANNEL_LAYERS = {
    "default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}
}

# Static files: no manifest/collectstatic requirement during tests.
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

# Faster password hashing for tests.
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

# Disable axes lockout interference between tests.
AXES_ENABLED = False
AXES_FAILURE_LIMIT = 1000

# Deterministic, offline translation: no LibreTranslate HTTP calls in tests.
LIBRETRANSLATE_URL = "http://127.0.0.1:1"

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"