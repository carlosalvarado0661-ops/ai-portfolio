#!/usr/bin/env bash
# Render Start Command: bash start.sh
#   1. apply database migrations (the SQLite file lives on the persistent disk)
#   2. create any missing starting content (safe to repeat; never overwrites edits)
#   3. start the gunicorn web server on the port Render provides
set -o errexit

mkdir -p "${DJANGO_MEDIA_ROOT:-media}"
python manage.py migrate --no-input
python manage.py seed_portfolio
exec gunicorn portfolio_site.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --access-logfile -
