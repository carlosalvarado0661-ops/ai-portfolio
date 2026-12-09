from django.urls import path

from . import views, workflow_views

app_name = 'portfolio'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('projects/', views.project_list, name='project_list'),
    path('projects/<slug:slug>/', views.project_detail, name='project_detail'),
    # Projects with an n8n workflow (see workflow_views.py)
    path('projects/<slug:slug>/workflow/', workflow_views.workflow_page, name='workflow_page'),
    path('projects/<slug:slug>/workflow.json', workflow_views.workflow_download, name='workflow_download'),
    path('projects/<slug:slug>/demo/chat/', workflow_views.demo_chat, name='demo_chat'),
    path('projects/<slug:slug>/demo/reset/', workflow_views.demo_reset, name='demo_reset'),
    path('skills/', views.skills, name='skills'),
    path('resume/', views.resume, name='resume'),
    path('contact/', views.contact, name='contact'),
]
