"""
Django settings for Carlos Alvarado's AI portfolio.

Local development needs no environment variables: DEBUG is on, the database is a
SQLite file in the project folder, uploads go to ./media and email notifications
are printed to the console.

On Render (which sets RENDER=true) environment variables switch on the live setup:
  DJANGO_SECRET_KEY    required; the site refuses to start without it
  DJANGO_DEBUG=0       required
  DJANGO_SQLITE_PATH   SQLite file on the persistent disk, e.g. /var/data/db.sqlite3
  DJANGO_MEDIA_ROOT    uploads on the persistent disk, e.g. /var/data/media
  DATABASE_URL         optional: use PostgreSQL instead of SQLite
  EMAIL_HOST, ...      optional: SMTP for contact-form notifications
  N8N_JOB_SEARCH_WEBHOOK_URL, N8N_DEMO_SECRET
                       optional: connect the Job Search Agent chat to n8n (live mode)
See README.md for the full table.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from .deploy import database_from_url

BASE_DIR = Path(__file__).resolve().parent.parent


def env_flag(name, default='0'):
    return os.environ.get(name, default).strip().lower() in ('1', 'true', 'yes', 'on')


# --- Core -----------------------------------------------------------------------

# Local-only key. The live site must set its own DJANGO_SECRET_KEY.
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'local-dev-only-key-not-used-in-production-7q!m2x#v9c@p4z',
)

DEBUG = env_flag('DJANGO_DEBUG', '1')

# Running as the live site: on Render (RENDER=true) or when DJANGO_DEPLOYED=1.
DEPLOYED = os.environ.get('RENDER') == 'true' or env_flag('DJANGO_DEPLOYED')
if DEPLOYED and (DEBUG or 'DJANGO_SECRET_KEY' not in os.environ):
    raise ImproperlyConfigured('The live site needs DJANGO_DEBUG=0 and its own DJANGO_SECRET_KEY.')

ALLOWED_HOSTS = ['127.0.0.1', 'localhost', 'testserver']
# Render's onrender.com hostname (set by Render) plus any custom domains.
_live_hosts = [
    h.strip()
    for h in [os.environ.get('RENDER_EXTERNAL_HOSTNAME', '')]
    + os.environ.get('DJANGO_ALLOWED_HOSTS', '').split(',')
    if h.strip()
]
ALLOWED_HOSTS += _live_hosts
CSRF_TRUSTED_ORIGINS = [f'https://{h}' for h in _live_hosts]


# --- Applications ---------------------------------------------------------------

INSTALLED_APPS = [
    'portfolio',
    'accounts',
    'django_bootstrap5',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sitemaps',
]

MIDDLEWARE = [
    'portfolio_site.deploy.ClientAddressMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'portfolio_site.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'portfolio.context_processors.site',
            ],
        },
    },
]

WSGI_APPLICATION = 'portfolio_site.wsgi.application'


# --- Database -------------------------------------------------------------------
# SQLite by default. On Render it lives on the persistent disk (DJANGO_SQLITE_PATH),
# so it survives deploys. WAL mode and IMMEDIATE transactions let the two gunicorn
# workers read while the admin writes. Setting DATABASE_URL switches to PostgreSQL
# with no code change.

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': Path(os.environ.get('DJANGO_SQLITE_PATH') or BASE_DIR / 'db.sqlite3'),
        'OPTIONS': {
            'transaction_mode': 'IMMEDIATE',
            'timeout': 20,
            'init_command': 'PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;',
        },
    }
}
if os.environ.get('DATABASE_URL'):
    DATABASES['default'] = database_from_url(os.environ['DATABASE_URL'])

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# --- Authentication -------------------------------------------------------------
# Visitors never need an account. Logging in is for the site owner (staff), who can
# preview draft projects and jump to the admin from any page.

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'portfolio:home'
LOGOUT_REDIRECT_URL = 'portfolio:home'


# --- Internationalization -------------------------------------------------------

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'America/Chicago'
USE_I18N = True
USE_TZ = True


# --- Static files and uploads ---------------------------------------------------

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'  # collectstatic gathers files here; WhiteNoise serves them

# Uploaded screenshots, headshot and résumé. On Render this points at the persistent
# disk so uploads survive deploys; WhiteNoise cannot serve files uploaded at runtime,
# so portfolio_site/urls.py serves MEDIA_URL itself.
MEDIA_URL = '/media/'
MEDIA_ROOT = Path(os.environ.get('DJANGO_MEDIA_ROOT') or BASE_DIR / 'media')
SERVE_MEDIA = DEBUG or bool(os.environ.get('DJANGO_MEDIA_ROOT'))

STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {
        # Live: compressed files with content hashes in their names, cached long-term.
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'
        if DEPLOYED
        else 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
}

# Upload limits (also enforced by portfolio/validators.py).
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024


# --- Bootstrap ------------------------------------------------------------------

BOOTSTRAP5 = {
    'set_placeholder': False,  # visible labels are clearer and more accessible
}


# --- Email (Django 6.1 MAILERS) -------------------------------------------------
# Contact messages are always stored in the database. When EMAIL_HOST is set, the
# owner is also notified by email. Without it: locally the notification is printed
# to the console; on the live site email is simply off (no mailer is defined).

_silenced_checks = []

if os.environ.get('EMAIL_HOST'):
    MAILERS = {
        'default': {
            'BACKEND': 'django.core.mail.backends.smtp.EmailBackend',
            'OPTIONS': {
                'host': os.environ['EMAIL_HOST'],
                'port': int(os.environ.get('EMAIL_PORT', '587')),
                'username': os.environ.get('EMAIL_HOST_USER', ''),
                'password': os.environ.get('EMAIL_HOST_PASSWORD', ''),
                'use_tls': env_flag('EMAIL_USE_TLS', '1'),
                'timeout': 10,
            },
        },
    }
elif DEPLOYED:
    MAILERS = {}
    _silenced_checks.append('mail.W001')  # intentional: no SMTP configured yet
else:
    MAILERS = {
        'default': {'BACKEND': 'django.core.mail.backends.console.EmailBackend'},
    }
DEFAULT_FROM_EMAIL = os.environ.get('DJANGO_FROM_EMAIL', 'Portfolio <no-reply@localhost>')
# Where contact-form notifications go. Empty: the email saved on the Profile, if any.
CONTACT_NOTIFY_EMAIL = os.environ.get('CONTACT_NOTIFY_EMAIL', '')

# Contact form: at most this many messages per visitor address per hour.
CONTACT_RATE_LIMIT = int(os.environ.get('CONTACT_RATE_LIMIT', '5'))


# --- Cache (rate limits) --------------------------------------------------------
# A database cache, so both gunicorn workers share one count per visitor. Its table
# is created by migration portfolio/0003_create_cache_table.

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'portfolio_cache',
        'OPTIONS': {'MAX_ENTRIES': 5000},
    }
}


# --- Live n8n demo (Job Search Agent) -------------------------------------------
# The chat on the Job Search Agent page talks to Django, never to n8n directly.
# Django forwards each message to the n8n webhook with a secret header, so the
# webhook address and secret stay on the server. Without both values the chat runs
# in clearly labelled demonstration mode with sample results.

N8N_JOB_SEARCH_WEBHOOK_URL = os.environ.get('N8N_JOB_SEARCH_WEBHOOK_URL', '').strip()
N8N_DEMO_SECRET = os.environ.get('N8N_DEMO_SECRET', '').strip()
N8N_DEMO_HEADER = os.environ.get('N8N_DEMO_HEADER', 'X-Portfolio-Demo-Key').strip()
N8N_DEMO_TIMEOUT = int(os.environ.get('N8N_DEMO_TIMEOUT', '45'))      # seconds to wait for the agent
DEMO_RATE_PER_HOUR = int(os.environ.get('DEMO_RATE_PER_HOUR', '10'))  # messages per visitor per hour
DEMO_DAILY_LIMIT = int(os.environ.get('DEMO_DAILY_LIMIT', '60'))      # live messages per day, whole site
DEMO_MAX_TURNS = int(os.environ.get('DEMO_MAX_TURNS', '12'))          # messages per conversation
DEMO_MAX_MESSAGE_CHARS = 500

# The "Ask about Carlos" chat bubble on every page: a Chatbase agent trained on this
# site's public pages. The agent ID is public by design (it is in every page's HTML).
# Set CHATBASE_AGENT_ID to an empty value on Render to hide the bubble.
CHATBASE_AGENT_ID = os.environ.get('CHATBASE_AGENT_ID', 'Liqr5d_UM2wZArmCmNhzV').strip()


# --- Security -------------------------------------------------------------------

X_FRAME_OPTIONS = 'DENY'  # pages are never framed; uploads allow same-origin (see urls.py)
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

# Number of proxies in front of the app (Render: one). Used for the visitor's real IP.
PROXY_HOPS = int(os.environ.get('DJANGO_PROXY_HOPS', '1')) if DEPLOYED else 0

if DEPLOYED:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    # Browsers remember to use HTTPS only. Starts at one hour; raise once the site is settled.
    SECURE_HSTS_SECONDS = int(os.environ.get('DJANGO_HSTS_SECONDS', '3600'))
    # Not for an onrender.com address: its other subdomains belong to other Render
    # customers, and the preload list is a long commitment. Revisit with a custom domain.
    _silenced_checks += ['security.W005', 'security.W021']

SILENCED_SYSTEM_CHECKS = _silenced_checks

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'root': {'handlers': ['console'], 'level': 'WARNING'},  # errors appear in Render's logs
}
