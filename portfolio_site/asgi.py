"""
ASGI entry point (not used on Render, which runs gunicorn with WSGI).
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio_site.settings')

application = get_asgi_application()
