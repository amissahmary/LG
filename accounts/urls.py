from django.urls import path
from django.contrib.auth import views as auth_views

# from dashboard import views
from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('users/', views.user_list, name='user_list'),
    path('users/add/', views.user_create, name='user_create'),
    path('users/<int:pk>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:pk>/password/', views.user_password, name='user_password'),
    path('password/', auth_views.PasswordChangeView.as_view(
    template_name='registration/password_change.html',
    success_url='/'), name='password_change'),
    # path('register/', views.register_view, name='register'),
]