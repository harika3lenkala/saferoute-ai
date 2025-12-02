from django.urls import path
from . import views

urlpatterns = [
    path('start/', views.start_trip_form, name='start_trip'),
    path('api/suggest/', views.suggest_routes, name='suggest_routes'),
]
