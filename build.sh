#!/usr/bin/env bash
# Render Build Command: bash build.sh
# Installs dependencies and collects static files (served by WhiteNoise).
# The database is NOT touched here: the persistent disk that holds it is only
# mounted when the service runs, so migrations happen in start.sh.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
