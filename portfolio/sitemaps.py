"""sitemap.xml: the main pages plus every published project."""

from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Project


class StaticViewSitemap(Sitemap):
    changefreq = 'monthly'

    def items(self):
        return ['home', 'about', 'project_list', 'skills', 'resume', 'contact']

    def location(self, item):
        return reverse(f'portfolio:{item}')

    def priority(self, item):
        return 1.0 if item == 'home' else 0.7


class ProjectSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.8

    def items(self):
        return Project.objects.published()

    def lastmod(self, project):
        return project.updated_at


sitemaps = {'pages': StaticViewSitemap, 'projects': ProjectSitemap}
