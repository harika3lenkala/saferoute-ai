from django.urls import path
from . import views

urlpatterns = [
    path('create/<int:route_id>/', views.create_trip, name='create_trip'),
    path('detail/<int:trip_id>/', views.trip_detail, name='trip_detail'),
    path('list/', views.my_trips, name='my_trips'),
    path('update-location/<int:trip_id>/', views.update_location, name='update_location'),
    path('sos/', views.sos_trigger, name='sos_trigger'),
    path('track/<uuid:slug>/', views.public_track, name='public_track'),
    path('rate/<int:trip_id>/', views.rate_trip, name='rate_trip'),
    # API Endpoints
    path('api/track/<uuid:slug>/', views.get_trip_status, name='get_trip_status'),
    path('api/nearby-users/', views.get_nearby_users, name='get_nearby_users'),
]
