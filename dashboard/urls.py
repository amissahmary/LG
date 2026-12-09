from . import views
from django.urls import path

urlpatterns = [
    path('', views.home, name='dashboard'),
    path('finance-test/', views.finance_test, name='finance_test'),
]