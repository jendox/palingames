import os
from decimal import Decimal
from pathlib import Path

import dj_database_url
import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env()

env.read_env(os.path.join(BASE_DIR, ".env"))

SECRET_KEY = env("DJANGO_SECRET_KEY")

DEBUG = env.bool("DJANGO_DEBUG", default=False)

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

CSRF_TRUSTED_ORIGINS = env.list(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    default=["https://*.ngrok-free.app"],
)

DJANGO_USE_WHITENOISE = env.bool("DJANGO_USE_WHITENOISE", default=not DEBUG)

# Proxy/HTTPS (Caddy/nginx)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = env.bool("SESSION_COOKIE_SECURE", default=not DEBUG)
CSRF_COOKIE_SECURE = env.bool("CSRF_COOKIE_SECURE", default=not DEBUG)

# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.postgres",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    # allauth core
    "allauth",
    "allauth.account",
    "allauth.headless",
    # allauth social
    "allauth.socialaccount",
    "allauth.socialaccount.providers.google",
    "allauth.socialaccount.providers.yandex",

    "django_tailwind_cli",
    "django_celery_beat",
    # my apps
    "apps.access.apps.AccessConfig",
    "apps.core.apps.CoreConfig",
    "apps.users.apps.UsersConfig",
    "apps.pages.apps.PagesConfig",
    "apps.products.apps.ProductsConfig",
    "apps.cart.apps.CartConfig",
    "apps.favorites.apps.FavoritesConfig",
    "apps.orders.apps.OrdersConfig",
    "apps.payments.apps.PaymentsConfig",
    "apps.notifications.apps.NotificationsConfig",
    "apps.promocodes.apps.PromocodesConfig",
    "apps.custom_games.apps.CustomGamesConfig",
    "apps.emails.apps.EmailsConfig",
    "apps.managed_links.apps.ManagedLinksConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    *(
        ("whitenoise.middleware.WhiteNoiseMiddleware",)
        if DJANGO_USE_WHITENOISE
        else ()
    ),
    "apps.core.middleware.RequestContextLoggingMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "apps.core.rate_limit_middleware.AuthRateLimitMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # allauth
    "allauth.account.middleware.AccountMiddleware",
]

if DJANGO_USE_WHITENOISE:
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
        },
    }

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    # allauth
    "allauth.account.auth_backends.AuthenticationBackend",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            os.path.join(BASE_DIR, "templates"),
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.analytics",
                "apps.core.context_processors.default_currency",
                "apps.core.context_processors.seo_defaults",
                "apps.core.context_processors.support_contact",
                "apps.core.context_processors.promo_site_banner",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

AUTH_USER_MODEL = "users.CustomUser"

# Database

DATABASE_URL = env.str("DATABASE_URL")

DATABASES = {
    "default": dj_database_url.parse(
        url=DATABASE_URL,
        conn_max_age=600,
        conn_health_checks=True,
    ),
}

# Password hashes
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher",
    "django.contrib.auth.hashers.BCryptSHA256PasswordHasher",
    "django.contrib.auth.hashers.ScryptPasswordHasher",
]

# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Internationalization

LANGUAGE_CODE = "ru-ru"

TIME_ZONE = "Europe/Minsk"

USE_I18N = True

USE_TZ = True

REDIS_URL = env.str("REDIS_URL", default="redis://localhost:6379/0")

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": env.str("CACHE_REDIS_URL", default=REDIS_URL),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "KEY_PREFIX": "palingames",
    },
    "rate_limit": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": env.str("RATE_LIMIT_REDIS_URL", default=REDIS_URL),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "KEY_PREFIX": "palingames",
        "TIMEOUT": None,
    },
}

CELERY_BROKER_URL = env.str("CELERY_BROKER_URL", default=REDIS_URL)
CELERY_RESULT_BACKEND = env.str("CELERY_RESULT_BACKEND", default=REDIS_URL)
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = env.int("CELERY_TASK_TIME_LIMIT", default=300)
CELERY_TASK_SOFT_TIME_LIMIT = env.int("CELERY_TASK_SOFT_TIME_LIMIT", default=270)
CELERY_TASK_ACKS_LATE = env.bool("CELERY_TASK_ACKS_LATE", default=True)
CELERY_TASK_REJECT_ON_WORKER_LOST = env.bool("CELERY_TASK_REJECT_ON_WORKER_LOST", default=True)
CELERY_TASK_ALWAYS_EAGER = env.bool("CELERY_TASK_ALWAYS_EAGER", default=False)
CELERY_TASK_EAGER_PROPAGATES = env.bool("CELERY_TASK_EAGER_PROPAGATES", default=True)
CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"
CELERY_WORKER_HIJACK_ROOT_LOGGER = False

EXPRESS_PAY_TOKEN = env.str("EXPRESS_PAY_TOKEN", default="test-token")
EXPRESS_PAY_REQUEST_SECRET_WORD = env.str("EXPRESS_PAY_REQUEST_SECRET_WORD", default="secret")
EXPRESS_PAY_WEBHOOK_SECRET_WORD = env.str("EXPRESS_PAY_WEBHOOK_SECRET_WORD", default="secret")
EXPRESS_PAY_USE_SIGNATURE = env.bool("EXPRESS_PAY_USE_SIGNATURE", default=True)
EXPRESS_PAY_IS_TEST = env.bool("EXPRESS_PAY_IS_TEST", default=True)
EXPRESS_PAY_INVOICE_LIFETIME_HOURS = env.int("EXPRESS_PAY_INVOICE_LIFETIME_HOURS", default=24)
PAYMENTS_STATUS_SYNC_BATCH_SIZE = env.int("PAYMENTS_STATUS_SYNC_BATCH_SIZE", default=50)
PAYMENTS_STATUS_SYNC_MIN_INTERVAL_SECONDS = env.int("PAYMENTS_STATUS_SYNC_MIN_INTERVAL_SECONDS", default=300)

S3_ENDPOINT_URL = env.str("S3_ENDPOINT_URL", default="http://127.0.0.1:9000")
S3_ACCESS_KEY_ID = env.str("S3_ACCESS_KEY_ID", default="minioadmin")
S3_SECRET_ACCESS_KEY = env.str("S3_SECRET_ACCESS_KEY", default="minioadmin123")
S3_REGION_NAME = env.str("S3_REGION_NAME", default=None)
S3_BUCKET_NAME = env.str("S3_BUCKET_NAME", default="products")
S3_ADDRESSING_STYLE = env.str("S3_ADDRESSING_STYLE", default="path")
S3_PRESIGNED_EXPIRE_SECONDS = env.int("S3_PRESIGNED_EXPIRE_SECONDS", default=120)
S3_USE_SSL = env.bool("S3_USE_SSL", default=False)
S3_CONNECT_TIMEOUT_SECONDS = env.int("S3_CONNECT_TIMEOUT_SECONDS", default=5)
S3_READ_TIMEOUT_SECONDS = env.int("S3_READ_TIMEOUT_SECONDS", default=20)
S3_MAX_POOL_CONNECTIONS = env.int("S3_MAX_POOL_CONNECTIONS", default=10)
S3_RETRY_MAX_ATTEMPTS = env.int("S3_RETRY_MAX_ATTEMPTS", default=3)
S3_RETRY_MODE = env.str("S3_RETRY_MODE", default="standard")
S3_PRODUCT_IMAGES_ENABLED = env.bool("S3_PRODUCT_IMAGES_ENABLED", default=False)
S3_PRODUCT_IMAGES_PREFIX = env.str("S3_PRODUCT_IMAGES_PREFIX", default="previews")
S3_PRODUCT_IMAGES_PUBLIC_BASE_URL = env.str("S3_PRODUCT_IMAGES_PUBLIC_BASE_URL", default="")
PRODUCT_IMAGE_DELETE_TASK_MAX_RETRIES = env.int("PRODUCT_IMAGE_DELETE_TASK_MAX_RETRIES", default=3)
PRODUCT_IMAGE_THUMB_MAX_SOURCE_BYTES = env.int("PRODUCT_IMAGE_THUMB_MAX_SOURCE_BYTES", default=52_428_800)
PRODUCT_IMAGE_THUMB_STALE_DELETE_DELAY_SECONDS = env.int(
    "PRODUCT_IMAGE_THUMB_STALE_DELETE_DELAY_SECONDS",
    default=86400,
)
PRODUCT_ADMIN_SAVE_LOCK_SECONDS = env.int("PRODUCT_ADMIN_SAVE_LOCK_SECONDS", default=120)

# Home «Популярные материалы»: raw strings, parsed/validated at runtime in
# apps.products.services.home_popular.get_popular_settings()
HOME_POPULAR_PRODUCTS_LIMIT = env.str("HOME_POPULAR_PRODUCTS_LIMIT", default="6")
HOME_POPULAR_PRODUCTS_WINDOW_DAYS = env.str("HOME_POPULAR_PRODUCTS_WINDOW_DAYS", default="30")
HOME_POPULAR_PRODUCTS_MIN_ORDERS = env.str("HOME_POPULAR_PRODUCTS_MIN_ORDERS", default="2")
HOME_POPULAR_PRODUCTS_CACHE_TTL = env.str("HOME_POPULAR_PRODUCTS_CACHE_TTL", default="3600")

# S3 admin files upload
ADMIN_DIRECT_S3_UPLOAD_ENABLED = env.bool("ADMIN_DIRECT_S3_UPLOAD_ENABLED", default=False)
ADMIN_DIRECT_S3_UPLOAD_MAX_BYTES = env.int("ADMIN_DIRECT_S3_UPLOAD_MAX_BYTES", default=524288000)
ADMIN_DIRECT_S3_UPLOAD_PRESIGN_TTL_SECONDS = env.int("ADMIN_DIRECT_S3_UPLOAD_PRESIGN_TTL_SECONDS", default=900)
ADMIN_DIRECT_S3_UPLOAD_ALLOWED_EXTENSIONS = env.str(
    "ADMIN_DIRECT_S3_UPLOAD_ALLOWED_EXTENSIONS",
    default=".zip,.pdf,.rar,.7z",
)

S3_MANAGED_LINKS_BUCKET_NAME = env.str("S3_MANAGED_LINKS_BUCKET_NAME", default="qr-assets")
MANAGED_LINK_DIRECT_S3_UPLOAD_ENABLED = env.bool("MANAGED_LINK_DIRECT_S3_UPLOAD_ENABLED", default=False)
MANAGED_LINK_UPLOAD_MAX_BYTES = env.int("MANAGED_LINK_UPLOAD_MAX_BYTES", default=524288000)
MANAGED_LINK_UPLOAD_PRESIGN_TTL_SECONDS = env.int("MANAGED_LINK_UPLOAD_PRESIGN_TTL_SECONDS", default=900)
MANAGED_LINK_UPLOAD_ALLOWED_EXTENSIONS = env.str(
    "MANAGED_LINK_UPLOAD_ALLOWED_EXTENSIONS",
    default=".pdf,.png,.jpg,.jpeg,.webp,.gif,.bmp,.tif,.tiff",
)
MANAGED_LINK_REDIRECT_IP_RATE_LIMIT = env.int("MANAGED_LINK_REDIRECT_IP_RATE_LIMIT", default=60)
MANAGED_LINK_REDIRECT_IP_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "MANAGED_LINK_REDIRECT_IP_RATE_LIMIT_WINDOW_SECONDS",
    default=60,
)
MANAGED_LINK_QR_PNG_SIZE_PX = env.int("MANAGED_LINK_QR_PNG_SIZE_PX", default=1200)
MANAGED_LINK_QR_BOX_SIZE = env.int("MANAGED_LINK_QR_BOX_SIZE", default=12)
MANAGED_LINK_QR_LOGO_MAX_BYTES = env.int("MANAGED_LINK_QR_LOGO_MAX_BYTES", default=262144)

SITE_BASE_URL = env.str("SITE_BASE_URL", default="http://127.0.0.1:8000")
ANALYTICS_ENABLED = env.bool("ANALYTICS_ENABLED", default=False)
GTM_ID = env.str("GTM_ID", default="")
GA4_MEASUREMENT_ID = env.str("GA4_MEASUREMENT_ID", default="")
GA4_API_SECRET = env.str("GA4_API_SECRET", default="")
YANDEX_METRIKA_ID = env.str("YANDEX_METRIKA_ID", default="")
YANDEX_METRIKA_MEASUREMENT_TOKEN = env.str("YANDEX_METRIKA_MEASUREMENT_TOKEN", default="")
YANDEX_METRIKA_SERVER_EVENTS_ENABLED = env.bool("YANDEX_METRIKA_SERVER_EVENTS_ENABLED", default=False)
META_PIXEL_ID = env.str("META_PIXEL_ID", default="")
CLARITY_PROJECT_ID = env.str("CLARITY_PROJECT_ID", default="")
COOKIE_CONSENT_POLICY_VERSION = env.int("COOKIE_CONSENT_POLICY_VERSION", default=1)
COOKIE_CONSENT_MAX_AGE_SECONDS = env.int("COOKIE_CONSENT_MAX_AGE_SECONDS", default=180 * 24 * 60 * 60)
PERSONAL_DATA_POLICY_VERSION = env.int("PERSONAL_DATA_POLICY_VERSION", default=1)
GUEST_ACCESS_EXPIRE_HOURS = env.int("GUEST_ACCESS_EXPIRE_HOURS", default=24)
GUEST_ACCESS_MAX_DOWNLOADS = env.int("GUEST_ACCESS_MAX_DOWNLOADS", default=3)
GUEST_ACCESS_EMAIL_OUTBOX_SENT_RETENTION_DAYS = env.int("GUEST_ACCESS_EMAIL_OUTBOX_SENT_RETENTION_DAYS", default=30)
GUEST_ACCESS_EMAIL_OUTBOX_FAILED_RETENTION_DAYS = env.int("GUEST_ACCESS_EMAIL_OUTBOX_FAILED_RETENTION_DAYS", default=90)
APP_DATA_ENCRYPTION_KEY = env.str("APP_DATA_ENCRYPTION_KEY")
SENTRY_DSN = env.str("SENTRY_DSN", default="")
SENTRY_ENVIRONMENT = env.str("SENTRY_ENVIRONMENT", default="development" if DEBUG else "production")
SENTRY_RELEASE = env.str("SENTRY_RELEASE", default="")
SENTRY_TRACES_SAMPLE_RATE = env.float("SENTRY_TRACES_SAMPLE_RATE", default=0.0)

# Static files (CSS, JavaScript, Images)

STATIC_URL = "/static/"
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, "assets"),
    os.path.join(BASE_DIR, "static"),
]

# Media files
MEDIA_URL = "/media/"
MEDIA_ROOT = os.path.join(BASE_DIR, "media")

# Default primary key field type

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        # "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
}

# All Auth
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*", "privacy_consent*"]
ACCOUNT_EMAIL_VERIFICATION = "mandatory"  # подтверждение обязательно
ACCOUNT_UNIQUE_EMAIL = True

ACCOUNT_CHANGE_EMAIL = True
ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True
ACCOUNT_EMAIL_CONFIRMATION_ANONYMOUS_REDIRECT_URL = "/accounts/email-confirmed/"
ACCOUNT_EMAIL_NOTIFICATIONS = True
ACCOUNT_LOGIN_ON_PASSWORD_RESET = True
ACCOUNT_ADAPTER = "apps.users.adapters.AccountAdapter"
SOCIALACCOUNT_ADAPTER = "apps.users.social_adapter.SocialAccountAdapter"
ACCOUNT_SIGNUP_FORM_CLASS = "apps.users.forms.SignupWithPrivacyForm"

SESSION_COOKIE_AGE = env.int("SESSION_COOKIE_AGE", default=14 * 24 * 60 * 60)

HEADLESS_SERVE_SPECIFICATION = True
HEADLESS_ONLY = True  # отключаем обычные account views

# Deep links for headless flows (used in emails and other redirects).
# We keep users on the home page and let frontend JS open the needed modal.
HEADLESS_FRONTEND_URLS = {
    "account_signup": "/?dialog=signup",
    "account_confirm_email": "/?dialog=confirm-email&key={key}",
    "account_reset_password": "/?dialog=password-reset",
    "account_reset_password_from_key": "/?dialog=password-reset&key={key}",
    "socialaccount_login_error": "/?dialog=login&social_error=1",
}

LOGIN_REDIRECT_URL = "/"
# ACCOUNT_LOGOUT_REDIRECT_URL = "/"

SITE_ID = 1

EMAIL_BACKEND = env.str("EMAIL_BACKEND", default="django.core.mail.backends.smtp.EmailBackend")
EMAIL_HOST = env.str("EMAIL_HOST", default="localhost")
EMAIL_PORT = env.int("EMAIL_PORT", default=25)
EMAIL_HOST_USER = env.str("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env.str("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=False)
EMAIL_USE_SSL = env.bool("EMAIL_USE_SSL", default=False)
EMAIL_TIMEOUT = env.int("EMAIL_TIMEOUT", default=30)
DEFAULT_FROM_EMAIL = env.str("DEFAULT_FROM_EMAIL", default="noreply@palingames.by")
SERVER_EMAIL = env.str("SERVER_EMAIL", default=DEFAULT_FROM_EMAIL)
SUPPORT_EMAIL = env.str("SUPPORT_EMAIL", default="support@palingames.by")
CUSTOM_GAME_ADMIN_EMAILS = env.list("CUSTOM_GAME_ADMIN_EMAILS", default=[])
REVIEW_ADMIN_EMAILS = env.list("REVIEW_ADMIN_EMAILS", default=[])
REVIEW_REWARD_DISCOUNT_PERCENT = env.int("REVIEW_REWARD_DISCOUNT_PERCENT", default=10)
REVIEW_REWARD_VALID_DAYS = env.int("REVIEW_REWARD_VALID_DAYS", default=14)
ORDER_REWARD_DISCOUNT_PERCENT = env.int("ORDER_REWARD_DISCOUNT_PERCENT", default=10)
ORDER_REWARD_VALID_DAYS = env.int("ORDER_REWARD_VALID_DAYS", default=14)
ORDER_REWARD_MIN_TOTAL_AMOUNT = Decimal(env.str("ORDER_REWARD_MIN_TOTAL_AMOUNT", default="25"))

TAILWIND_CLI_SRC_CSS = "tailwind/input.css"
TAILWIND_CLI_DIST_CSS = "css/tailwind.css"
TAILWIND_CLI_USE_MINIFY = env.bool("TAILWIND_CLI_USE_MINIFY", default=not DEBUG)
TAILWIND_CLI_VERSION = "4.1.18"
TAILWIND_CLI_AUTOMATIC_DOWNLOAD = False

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "logging_context": {
            "()": "apps.core.logging.LoggingContextFilter",
        },
    },
    "formatters": {
        "json": {
            "()": "apps.core.logging.JsonFormatter",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "filters": ["logging_context"],
            "formatter": "json",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": env.str("DJANGO_LOG_LEVEL", default="INFO"),
    },
    "loggers": {
        "django.server": {
            "handlers": ["console"],
            "level": env.str("DJANGO_LOG_LEVEL", default="INFO"),
            "propagate": False,
        },
        "httpx": {
            "level": "WARNING",
            "propagate": False,
        },
        "httpcore": {
            "level": "WARNING",
            "propagate": False,
        },
    },
}

# RATE LIMITS
CHECKOUT_CREATE_EMAIL_RATE_LIMIT = env.int("CHECKOUT_CREATE_EMAIL_RATE_LIMIT", default=5)
CHECKOUT_CREATE_EMAIL_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "CHECKOUT_CREATE_EMAIL_RATE_LIMIT_WINDOW_SECONDS",
    default=600,
)

CHECKOUT_CREATE_IP_RATE_LIMIT = env.int("CHECKOUT_CREATE_IP_RATE_LIMIT", default=20)
CHECKOUT_CREATE_IP_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "CHECKOUT_CREATE_IP_RATE_LIMIT_WINDOW_SECONDS",
    default=3600,
)

CHECKOUT_PROMO_APPLY_EMAIL_RATE_LIMIT = env.int("CHECKOUT_PROMO_APPLY_EMAIL_RATE_LIMIT", default=20)
CHECKOUT_PROMO_APPLY_EMAIL_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "CHECKOUT_PROMO_APPLY_EMAIL_RATE_LIMIT_WINDOW_SECONDS",
    default=600,
)

CHECKOUT_PROMO_APPLY_IP_RATE_LIMIT = env.int("CHECKOUT_PROMO_APPLY_IP_RATE_LIMIT", default=30)
CHECKOUT_PROMO_APPLY_IP_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "CHECKOUT_PROMO_APPLY_IP_RATE_LIMIT_WINDOW_SECONDS",
    default=600,
)

AUTH_LOGIN_EMAIL_RATE_LIMIT = env.int("AUTH_LOGIN_EMAIL_RATE_LIMIT", default=5)
AUTH_LOGIN_EMAIL_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "AUTH_LOGIN_EMAIL_RATE_LIMIT_WINDOW_SECONDS",
    default=600,
)

AUTH_LOGIN_IP_RATE_LIMIT = env.int("AUTH_LOGIN_IP_RATE_LIMIT", default=30)
AUTH_LOGIN_IP_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "AUTH_LOGIN_IP_RATE_LIMIT_WINDOW_SECONDS",
    default=600,
)

AUTH_SIGNUP_EMAIL_RATE_LIMIT = env.int("AUTH_SIGNUP_EMAIL_RATE_LIMIT", default=3)
AUTH_SIGNUP_EMAIL_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "AUTH_SIGNUP_EMAIL_RATE_LIMIT_WINDOW_SECONDS",
    default=3600,
)

AUTH_SIGNUP_IP_RATE_LIMIT = env.int("AUTH_SIGNUP_IP_RATE_LIMIT", default=10)
AUTH_SIGNUP_IP_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "AUTH_SIGNUP_IP_RATE_LIMIT_WINDOW_SECONDS",
    default=3600,
)

AUTH_PASSWORD_RESET_REQUEST_EMAIL_RATE_LIMIT = env.int("AUTH_PASSWORD_RESET_REQUEST_EMAIL_RATE_LIMIT", default=3)
AUTH_PASSWORD_RESET_REQUEST_EMAIL_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "AUTH_PASSWORD_RESET_REQUEST_EMAIL_RATE_LIMIT_WINDOW_SECONDS",
    default=3600,
)

AUTH_PASSWORD_RESET_REQUEST_IP_RATE_LIMIT = env.int("AUTH_PASSWORD_RESET_REQUEST_IP_RATE_LIMIT", default=10)
AUTH_PASSWORD_RESET_REQUEST_IP_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "AUTH_PASSWORD_RESET_REQUEST_IP_RATE_LIMIT_WINDOW_SECONDS",
    default=3600,
)

AUTH_PASSWORD_RESET_CONFIRM_KEY_RATE_LIMIT = env.int("AUTH_PASSWORD_RESET_CONFIRM_KEY_RATE_LIMIT", default=5)
AUTH_PASSWORD_RESET_CONFIRM_KEY_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "AUTH_PASSWORD_RESET_CONFIRM_KEY_RATE_LIMIT_WINDOW_SECONDS",
    default=600,
)

AUTH_PASSWORD_RESET_CONFIRM_IP_RATE_LIMIT = env.int("AUTH_PASSWORD_RESET_CONFIRM_IP_RATE_LIMIT", default=20)
AUTH_PASSWORD_RESET_CONFIRM_IP_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "AUTH_PASSWORD_RESET_CONFIRM_IP_RATE_LIMIT_WINDOW_SECONDS",
    default=600,
)

ACCOUNT_PASSWORD_CHANGE_USER_RATE_LIMIT = env.int("ACCOUNT_PASSWORD_CHANGE_USER_RATE_LIMIT", default=5)
ACCOUNT_PASSWORD_CHANGE_USER_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "ACCOUNT_PASSWORD_CHANGE_USER_RATE_LIMIT_WINDOW_SECONDS",
    default=600,
)

ACCOUNT_PASSWORD_CHANGE_IP_RATE_LIMIT = env.int("ACCOUNT_PASSWORD_CHANGE_IP_RATE_LIMIT", default=20)
ACCOUNT_PASSWORD_CHANGE_IP_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "ACCOUNT_PASSWORD_CHANGE_IP_RATE_LIMIT_WINDOW_SECONDS",
    default=600,
)

PRODUCT_DOWNLOAD_USER_RATE_LIMIT = env.int("PRODUCT_DOWNLOAD_USER_RATE_LIMIT", default=30)
PRODUCT_DOWNLOAD_USER_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "PRODUCT_DOWNLOAD_USER_RATE_LIMIT_WINDOW_SECONDS",
    default=300,
)

PRODUCT_DOWNLOAD_PRODUCT_RATE_LIMIT = env.int("PRODUCT_DOWNLOAD_PRODUCT_RATE_LIMIT", default=10)
PRODUCT_DOWNLOAD_PRODUCT_RATE_LIMIT_WINDOW_SECONDS = env.int(
    "PRODUCT_DOWNLOAD_PRODUCT_RATE_LIMIT_WINDOW_SECONDS",
    default=60,
)

SOCIALACCOUNT_PROVIDERS = {
    "google": {
        "APPS": [
            {
                "client_id": env.str("GOOGLE_OAUTH_CLIENT_ID"),
                "secret": env.str("GOOGLE_OAUTH_CLIENT_SECRET"),
                "key": "",
                "settings": {
                    "scope": ["profile", "email"],
                    "auth_params": {"access_type": "online"},
                },
            },
        ],
    },
    "yandex": {
        "APPS": [
            {
                "client_id": env.str("YANDEX_OAUTH_CLIENT_ID"),
                "secret": env.str("YANDEX_OAUTH_CLIENT_SECRET"),
                "key": "",
            },
        ],
    },
}
SOCIALACCOUNT_EMAIL_AUTHENTICATION = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True

TELEGRAM_BOT_TOKEN = env.str("TELEGRAM_BOT_TOKEN", default="")
TELEGRAM_FORUM_CHAT_ID = env.str("TELEGRAM_FORUM_CHAT_ID", default="")
TELEGRAM_NOTIFICATIONS_THREAD_ID = env.int("TELEGRAM_NOTIFICATIONS_THREAD_ID", default=0)
TELEGRAM_SUPPORT_THREAD_ID = env.int("TELEGRAM_SUPPORT_THREAD_ID", default=0)
TELEGRAM_INCIDENTS_THREAD_ID = env.int("TELEGRAM_INCIDENTS_THREAD_ID", default=0)
TELEGRAM_REDIS_URL = env.str("TELEGRAM_REDIS_URL", default=REDIS_URL)
TELEGRAM_OUTBOUND_STREAM = env.str("TELEGRAM_OUTBOUND_STREAM", default="telegram:outbound")
TELEGRAM_OUTBOUND_ACK_STREAM = env.str("TELEGRAM_OUTBOUND_ACK_STREAM", default="telegram:outbound:ack")
TELEGRAM_OUTBOUND_FAILED_STREAM = env.str("TELEGRAM_OUTBOUND_FAILED_STREAM", default="telegram:outbound:failed")
TELEGRAM_OUTBOUND_FEEDBACK_CONSUMER_GROUP = env.str(
    "TELEGRAM_OUTBOUND_FEEDBACK_CONSUMER_GROUP",
    default="django-telegram-feedback",
)
TELEGRAM_COMMAND_STREAM = env.str("TELEGRAM_COMMAND_STREAM", default="telegram:commands")
TELEGRAM_COMMAND_CONSUMER_GROUP = env.str("TELEGRAM_COMMAND_CONSUMER_GROUP", default="django-telegram-commands")
TELEGRAM_OUTBOX_DELIVERING_TIMEOUT_MINUTES = env.int(
    "TELEGRAM_OUTBOX_DELIVERING_TIMEOUT_MINUTES",
    default=30,
)
NOTIFICATION_OUTBOX_PROCESSING_TIMEOUT_MINUTES = env.int(
    "NOTIFICATION_OUTBOX_PROCESSING_TIMEOUT_MINUTES",
    default=15,
)
NOTIFICATION_OUTBOX_MAX_PROCESSING_ATTEMPTS = env.int(
    "NOTIFICATION_OUTBOX_MAX_PROCESSING_ATTEMPTS",
    default=10,
)
SUPPORT_TELEGRAM_URL = env.str("SUPPORT_TELEGRAM_URL", default="https://t.me/palingames_bot")
SUPPORT_INSTAGRAM_URL = env.str("SUPPORT_INSTAGRAM_URL", default="https://www.instagram.com/palingamess/")

INCIDENT_ALERT_DEDUPE_TTL_SECONDS = env.int("INCIDENT_ALERT_DEDUPE_TTL_SECONDS", default=900)
PAYMENT_WEBHOOK_INCIDENT_THRESHOLD = env.int("PAYMENT_WEBHOOK_INCIDENT_THRESHOLD", default=5)
PAYMENT_WEBHOOK_INCIDENT_WINDOW_SECONDS = env.int("PAYMENT_WEBHOOK_INCIDENT_WINDOW_SECONDS", default=600)
PAYMENT_STATUS_SYNC_INCIDENT_THRESHOLD = env.int("PAYMENT_STATUS_SYNC_INCIDENT_THRESHOLD", default=5)
PAYMENT_STATUS_SYNC_INCIDENT_WINDOW_SECONDS = env.int("PAYMENT_STATUS_SYNC_INCIDENT_WINDOW_SECONDS", default=900)
DOWNLOAD_DELIVERY_INCIDENT_THRESHOLD = env.int("DOWNLOAD_DELIVERY_INCIDENT_THRESHOLD", default=3)
DOWNLOAD_DELIVERY_INCIDENT_WINDOW_SECONDS = env.int("DOWNLOAD_DELIVERY_INCIDENT_WINDOW_SECONDS", default=900)
NOTIFICATION_OUTBOX_INCIDENT_THRESHOLD = env.int("NOTIFICATION_OUTBOX_INCIDENT_THRESHOLD", default=3)
NOTIFICATION_OUTBOX_INCIDENT_WINDOW_SECONDS = env.int("NOTIFICATION_OUTBOX_INCIDENT_WINDOW_SECONDS", default=900)
STORAGE_INCIDENT_THRESHOLD = env.int("STORAGE_INCIDENT_THRESHOLD", default=3)
STORAGE_INCIDENT_WINDOW_SECONDS = env.int("STORAGE_INCIDENT_WINDOW_SECONDS", default=900)
ORDER_DELIVERY_ALERT_DEDUPE_TTL_SECONDS = env.int("ORDER_DELIVERY_ALERT_DEDUPE_TTL_SECONDS", default=604800)
PRODUCT_SMOKE_CHECK_ALERT_DEDUPE_TTL_SECONDS = env.int(
    "PRODUCT_SMOKE_CHECK_ALERT_DEDUPE_TTL_SECONDS",
    default=604800,
)

INVOICE_PAYMENT_REMINDER_BEFORE_EXPIRY_HOURS = env.float(
    "INVOICE_PAYMENT_REMINDER_BEFORE_EXPIRY_HOURS",
    default=2.5,
)
INVOICE_PAYMENT_REMINDER_MIN_GAP_AFTER_FIRST_EMAIL_HOURS = env.float(
    "INVOICE_PAYMENT_REMINDER_MIN_GAP_AFTER_FIRST_EMAIL_HOURS",
    default=6.0,
)
