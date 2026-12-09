from django.urls import path
from . import views

urlpatterns = [
    path('', views.department_list, name='department_list'),
    path('add/', views.department_create, name='department_create'),
    path('<int:pk>/', views.department_detail, name='department_detail'),
    path('<int:pk>/edit/', views.department_update, name='department_update'),
    path('<int:pk>/delete/', views.department_delete, name='department_delete'),
    path('<int:pk>/add-member/', views.add_member, name='add_member'),
    path('membership/<int:pk>/role/', views.change_role, name='change_role'),
    path('membership/<int:pk>/remove/', views.remove_member, name='remove_member'),
]