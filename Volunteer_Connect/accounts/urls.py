from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='accounts/login.html',

        ),
        name='login'
    ),

    path(
        'redirect/',
        views.role_redirect,
        name='role_redirect'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(
            next_page='login'
        ),
        name='logout'
    ),

    path(
        'my-profile/',
        views.my_profile,
        name='my_profile'
    ),
]
