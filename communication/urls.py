from django.urls import path
from . import views

urlpatterns = [
    path('schedule/', views.scheduled_trips_list, name='scheduled_trips'),
    path('schedule/create/', views.create_scheduled_trip, name='create_schedule'),
    path('chat/<int:trip_id>/', views.chat_view, name='trip_chat'),
    path('chat/<int:trip_id>/messages/', views.get_messages, name='get_messages'),
    path('chat/<int:trip_id>/send/', views.send_message, name='send_message'),
]
