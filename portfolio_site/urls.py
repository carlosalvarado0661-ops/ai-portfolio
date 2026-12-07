"""
Top-level URL configuration.

    /                 portfolio pages (portfolio/urls.py)
    /accounts/        staff login and logout (accounts/urls.py)
    /admin/           Django admin: manage projects, profile, skills, messages
    /sitemap.xml      for search engines
    /robots.txt
    /media/...        uploaded files (see SERVE_MEDIA in settings.py)

Error pages (404, 500, 403) are the templates of the same name in templates/.
"""

from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.views.decorators.cache import cache_control
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.generic import TemplateView
from django.views.static import serve

from portfolio.sitemaps import sitemaps

admin.site.site_header = 'Carlos Alvarado · Portfolio admin'
admin.site.site_title = 'Portfolio admin'
admin.site.index_title = 'Manage portfolio content'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='sitemap'),
    path(
        'robots.txt',
        TemplateView.as_view(template_name='robots.txt', content_type='text/plain'),
        name='robots',
    ),
    path('', include('portfolio.urls')),
]

if settings.SERVE_MEDIA:
    # Uploads are few and small, so Django serves them directly from MEDIA_ROOT
    # (on Render: the persistent disk). Browsers may cache them for a day, and this
    # site's own pages may frame them (the résumé page embeds the PDF).
    media_view = xframe_options_sameorigin(cache_control(max_age=86400, public=True)(serve))
    urlpatterns += [
        re_path(
            r'^%s(?P<path>.*)$' % settings.MEDIA_URL.lstrip('/'),
            media_view,
            {'document_root': settings.MEDIA_ROOT},
            name='media',
        ),
    ]
