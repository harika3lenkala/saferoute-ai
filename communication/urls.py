from django.urls import path
from . import views

urlpatterns = [
    # Existing URLs (if any)
    
    # bSafe Features
    path('guardians/', views.GuardianListView.as_view(), name='guardian_list'),
    path('follow-me/', views.FollowMeView.as_view(), name='follow_me_start'),
    path('follow-me/<int:session_id>/checkin/', views.FollowMeView.as_view(), name='follow_me_checkin'),
    path('fake-call/', views.FakeCallView.as_view(), name='fake_call'),
    path('alarm/', views.AlarmView.as_view(), name='alarm'),
]
