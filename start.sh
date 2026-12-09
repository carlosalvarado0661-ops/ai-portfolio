#!/usr/bin/env bash
# Render Start Command: bash start.sh
#   1. apply database migrations (the SQLite file lives on the persistent disk)
#   2. create any missing starting content (safe to repeat; never overwrites edits)
#   3. start the gunicorn web server on the port Render provides
#
# Workers use threads (WEB_CONCURRENCY workers x 4 threads): a reply from the live
# n8n demo can take 10-45 seconds, and threads keep the rest of the site responsive
# while one request waits. The 75-second timeout covers the demo's 45-second limit.
set -o errexit

mkdir -p "${DJANGO_MEDIA_ROOT:-media}"
python manage.py migrate --no-input
python manage.py seed_portfolio
exec gunicorn portfolio_site.wsgi:application --bind "0.0.0.0:${PORT:-8000}" \
  --worker-class gthread --threads 4 --timeout 75 --access-logfile -
