"""
Staff sign-in. Visitors never need an account and there is no public sign-up:
logging in lets the site owner preview draft projects and reach the admin.
"""

from django.contrib.auth import views as auth_views
from django.urls import path

app_name = 'accounts'

urlpatterns = [
    path(
        'login/',
        auth_views.LoginView.as_view(redirect_authenticated_user=True),
        name='login',
    ),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),  # POST only
]
