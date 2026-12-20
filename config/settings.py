import os
from pathlib import Path
from datetime import timedelta
import environ
from django.core.exceptions import ImproperlyConfigured
from django.utils.translation import gettext_lazy as _


# ==========================================================
# PATH & ENVIRONMENT
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    SECRET_KEY=(str, 'django-insecure-production-ready-default-key'),
    ALLOWED_HOSTS=(list, ['127.0.0.1', 'localhost', 'web', '192.168.137.1']),
    CSRF_TRUSTED_ORIGINS=(list, []),
    REDIS_HOST=(str, 'redis'),
    REDIS_PORT=(int, 6379),
    POSTGRES_DB=(str, 'hotel_crm'),
    POSTGRES_USER=(str, 'postgres'),
    POSTGRES_PASSWORD=(str, 'postgres'),
    DB_HOST=(str, 'db'),
    DB_PORT=(str, '5432'),
    LIBRETRANSLATE_URL=(str, 'http://libretranslate:5000'),
    SESSION_COOKIE_SAMESITE=(str, 'Lax'),
)

# Read the .env file (if it exists)
env.read_env(os.path.join(BASE_DIR, '.env'))

# ==========================================================
# SECURITY & SESSION MANAGEMENT
# ==========================================================

SECRET_KEY = env('SECRET_KEY')
DEBUG = env('DEBUG')
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS')

# Production'da güvensiz SECRET_KEY ile açılmasını engelle
if not DEBUG and SECRET_KEY.startswith('django-insecure'):
    raise ImproperlyConfigured(
        "DEBUG=False iken güvensiz SECRET_KEY kullanılamaz. "
        ".env dosyasında yeni bir SECRET_KEY belirleyin."
    )

# Dynamic and default CSRF trusted origins (Type-Safe)
DEFAULT_CSRF_TRUSTED_ORIGINS: list[str] = [
    'http://127.0.0.1:8000',
    'http://localhost:8000',
    'http://127.0.0.1',
    'http://localhost',
    'http://192.168.137.1',
    'http://192.168.137.1:8000',
]
CSRF_TRUSTED_ORIGINS = list(set(DEFAULT_CSRF_TRUSTED_ORIGINS + env.list('CSRF_TRUSTED_ORIGINS')))

SESSION_COOKIE_SAMESITE = env('SESSION_COOKIE_SAMESITE')
# Nginx'in X-Forwarded-Proto başlığını set ettiği varsayılır
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Session policies
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_AGE = 1800  # 30 minutes
SESSION_SAVE_EVERY_REQUEST = True

SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = False

# ==========================================================
# TIMEZONE & INTERNATIONALIZATION (i18n / l10n)
# ==========================================================

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Europe/Istanbul'
USE_I18N = True
USE_TZ = True

LANGUAGES = [
    ('en', _('English')),
    ('tr', _('Turkish')),
]

LOCALE_PATHS = [
    BASE_DIR / 'locale',
]

# ==========================================================
# WSGI & ASGI & CHANNELS
# ==========================================================

ASGI_APPLICATION = 'config.asgi.application'
WSGI_APPLICATION = 'config.wsgi.application'

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [(env('REDIS_HOST'), env('REDIS_PORT'))],
        },
    },
}

# ==========================================================
# DATABASE (PostgreSQL)
# ==========================================================

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env('POSTGRES_DB'),
        'USER': env('POSTGRES_USER'),
        'PASSWORD': env('POSTGRES_PASSWORD'),
        'HOST': env('DB_HOST'),
        'PORT': env('DB_PORT'),
    }
}

# ==========================================================
# INSTALLED APPS
# ==========================================================

INSTALLED_APPS = [
    'daphne',  # Must be listed first
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party
    'rest_framework',
    'rest_framework.authtoken',  # TokenAuthentication için gerekli
    'channels',
    'axes',

    # Local Apps
    'accounts',
    'hotels',
    'chats',
]

AUTH_USER_MODEL = 'accounts.Staff'

# ==========================================================
# AUTHENTICATION & AXES CONFIGURATION
# ==========================================================

AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',
    'django.contrib.auth.backends.ModelBackend',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',  # i18n language resolution middleware
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'axes.middleware.AxesMiddleware',
]

# Axes security settings
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = timedelta(minutes=15)
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_PARAMETERS = ["username", "ip_address"]
AXES_LOCKOUT_TEMPLATE = 'admin/login.html'

# Nginx arkasında gerçek istemci IP'sini oku (aksi halde herkes nginx IP'si görünür)
AXES_IPWARE_PROXY_COUNT = 1
AXES_IPWARE_META_PRECEDENCE_ORDER = ['HTTP_X_FORWARDED_FOR', 'REMOTE_ADDR']

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.template.context_processors.i18n',  # i18n context processor
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# ==========================================================
# REST FRAMEWORK
# ==========================================================

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '60/minute',
        'user': '300/minute',
    }
}

# ==========================================================
# STATIC & MEDIA FILES
# ==========================================================

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

STATICFILES_DIRS = []
if (BASE_DIR / 'static').exists():
    STATICFILES_DIRS.append(BASE_DIR / 'static')

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# DEBUG'da manifest zorunluluğu yok (collectstatic çalışmadan da sayfalar açılır)
_STATICFILES_BACKEND = (
    "whitenoise.storage.CompressedStaticFilesStorage"
    if DEBUG
    else "whitenoise.storage.CompressedManifestStaticFilesStorage"
)

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": _STATICFILES_BACKEND,
    },
}

ROOT_URLCONF = 'config.urls'
LOGIN_URL = '/admin/login/'

# ==========================================================
# SERVICES (LibreTranslate)
# ==========================================================
LIBRETRANSLATE_URL = env('LIBRETRANSLATE_URL')
