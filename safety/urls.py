from django.urls import path
from . import views

urlpatterns = [
    path('tips/', views.safety_tips, name='safety_tips'),
    path('report/', views.report_incident, name='report_incident'),
]
