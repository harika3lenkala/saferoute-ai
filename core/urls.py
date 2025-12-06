from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('safety-tips/', views.safety_tips, name='safety_tips'),
    path('settings/', views.settings, name='settings'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]
