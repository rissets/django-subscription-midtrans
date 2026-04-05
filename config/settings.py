"""
Django settings for subscription-midtrans project.
"""
import os
from pathlib import Path

from decouple import config, Csv
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config("DJANGO_SECRET_KEY", default="django-insecure-change-me-in-production")
DEBUG = config("DJANGO_DEBUG", default=True, cast=bool)
ALLOWED_HOSTS = config("DJANGO_ALLOWED_HOSTS", default="*,localhost,127.0.0.1", cast=Csv())

INSTALLED_APPS = [
    # Unfold admin (must be before django.contrib.admin)
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "unfold.contrib.inlines",
    # Django core
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third party
    "rest_framework",
    "django_filters",
    "django_celery_beat",
    # Local apps
    "subscriptions",
    "example",
]

LOGIN_URL = "/example/login/"

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Database
db_engine = config("DB_ENGINE", default="django.db.backends.sqlite3")
if db_engine == "django.db.backends.sqlite3":
    DATABASES = {
        "default": {
            "ENGINE": db_engine,
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": db_engine,
            "NAME": config("DB_NAME", default="subscription_db"),
            "USER": config("DB_USER", default="postgres"),
            "PASSWORD": config("DB_PASSWORD", default=""),
            "HOST": config("DB_HOST", default="localhost"),
            "PORT": config("DB_PORT", default="5432"),
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Jakarta"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ─── REST Framework ───────────────────────────────────────────────────────────
REST_FRAMEWORK = {
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.BasicAuthentication",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
}

# ─── Celery ───────────────────────────────────────────────────────────────────
CELERY_BROKER_URL = config("CELERY_BROKER_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = config("CELERY_RESULT_BACKEND", default="redis://localhost:6379/0")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"

# ─── Midtrans ─────────────────────────────────────────────────────────────────
MIDTRANS_SERVER_KEY = config("MIDTRANS_SERVER_KEY", default="")
MIDTRANS_CLIENT_KEY = config("MIDTRANS_CLIENT_KEY", default="")
MIDTRANS_MERCHANT_ID = config("MIDTRANS_MERCHANT_ID", default="")
MIDTRANS_IS_PRODUCTION = config("MIDTRANS_IS_PRODUCTION", default=False, cast=bool)
MIDTRANS_NOTIFICATION_URL = config("MIDTRANS_NOTIFICATION_URL", default="")

# Computed Midtrans URLs
if MIDTRANS_IS_PRODUCTION:
    MIDTRANS_API_BASE_URL = "https://api.midtrans.com"
else:
    MIDTRANS_API_BASE_URL = "https://api.sandbox.midtrans.com"

# ─── Subscription Settings (customizable) ────────────────────────────────────
SUBSCRIPTION_SETTINGS = {
    # Grace period in days after subscription expires before disabling access
    "GRACE_PERIOD_DAYS": 3,
    # Auto-retry failed payments
    "AUTO_RETRY_FAILED_PAYMENTS": True,
    # Max retry attempts for failed subscription charges
    "MAX_RETRY_ATTEMPTS": 3,
    # Days between retry attempts
    "RETRY_INTERVAL_DAYS": 1,
    # Invoice auto-generation
    "AUTO_GENERATE_INVOICE": True,
    # Invoice number prefix
    "INVOICE_NUMBER_PREFIX": "INV",
    # Send email notifications
    "SEND_EMAIL_NOTIFICATIONS": True,
    # Days before expiry to send reminder
    "EXPIRY_REMINDER_DAYS": [7, 3, 1],
    # Currency
    "CURRENCY": "IDR",
    # Default payment expiry in minutes
    "PAYMENT_EXPIRY_MINUTES": 60,
}

# ─── Django Unfold ────────────────────────────────────────────────────────────
UNFOLD = {
    "SITE_TITLE": _("Subscription Management"),
    "SITE_HEADER": _("Subscription Admin"),
    "SITE_SYMBOL": "payments",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "COLORS": {
        "primary": {
            "50": "oklch(97.5% .014 254)",
            "100": "oklch(94.5% .033 254)",
            "200": "oklch(89.5% .063 254)",
            "300": "oklch(82% .119 254)",
            "400": "oklch(71% .194 254)",
            "500": "oklch(62% .243 254)",
            "600": "oklch(55% .255 254)",
            "700": "oklch(49% .238 254)",
            "800": "oklch(43% .199 254)",
            "900": "oklch(37% .162 254)",
            "950": "oklch(28% .128 254)",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "navigation": [
            {
                "title": _("Dashboard"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Dashboard"),
                        "icon": "dashboard",
                        "link": reverse_lazy("admin:index"),
                    },
                ],
            },
            {
                "title": _("Subscriptions"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Plans"),
                        "icon": "card_membership",
                        "link": reverse_lazy("admin:subscriptions_plan_changelist"),
                    },
                    {
                        "title": _("Subscriptions"),
                        "icon": "autorenew",
                        "link": reverse_lazy("admin:subscriptions_subscription_changelist"),
                    },
                    {
                        "title": _("Payments"),
                        "icon": "payments",
                        "link": reverse_lazy("admin:subscriptions_payment_changelist"),
                    },
                    {
                        "title": _("Invoices"),
                        "icon": "receipt_long",
                        "link": reverse_lazy("admin:subscriptions_invoice_changelist"),
                    },
                ],
            },
            {
                "title": _("Wallet"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Wallets"),
                        "icon": "account_balance_wallet",
                        "link": reverse_lazy("admin:subscriptions_wallet_changelist"),
                    },
                    {
                        "title": _("Wallet Transactions"),
                        "icon": "swap_vert",
                        "link": reverse_lazy("admin:subscriptions_wallettransaction_changelist"),
                    },
                    {
                        "title": _("Top Ups"),
                        "icon": "add_card",
                        "link": reverse_lazy("admin:subscriptions_topup_changelist"),
                    },
                ],
            },
            {
                "title": _("Notifications"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Webhook Logs"),
                        "icon": "webhook",
                        "link": reverse_lazy("admin:subscriptions_webhooklog_changelist"),
                    },
                    {
                        "title": _("Notification Logs"),
                        "icon": "notifications",
                        "link": reverse_lazy("admin:subscriptions_notificationlog_changelist"),
                    },
                ],
            },
            {
                "title": _("Users & Auth"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Users"),
                        "icon": "people",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Groups"),
                        "icon": "group",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                ],
            },
            {
                "title": _("Celery"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Periodic Tasks"),
                        "icon": "schedule",
                        "link": reverse_lazy("admin:django_celery_beat_periodictask_changelist"),
                    },
                ],
            },
        ],
    },
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "loggers": {
        "subscriptions": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": True,
        },
        "subscriptions.midtrans": {
            "handlers": ["console"],
            "level": "DEBUG",
            "propagate": False,
        },
    },
}
