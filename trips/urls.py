from django.urls import path
from . import views

urlpatterns = [
    path('create/<int:route_id>/', views.create_trip, name='create_trip'),
    path('detail/<int:trip_id>/', views.trip_detail, name='trip_detail'),
    path('list/', views.my_trips, name='my_trips'),
    path('sos/', views.sos_trigger, name='sos_trigger'),
    path('track/<uuid:slug>/', views.public_track, name='public_track'),
]
