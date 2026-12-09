from django.urls import path
from . import views

urlpatterns = [
    path('', views.reports_home, name='reports_home'),
    path('membership/', views.membership_report, name='membership_report'),
    path('attendance/', views.attendance_report, name='attendance_report'),
    path('finance/', views.finance_report, name='finance_report'),
]