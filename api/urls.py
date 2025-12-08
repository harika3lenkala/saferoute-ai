from django.urls import path
from .views import UserSyncView, DataSyncView, RouteSyncView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('user-sync/', UserSyncView.as_view(), name='user_sync'),
    path('data-sync/', DataSyncView.as_view(), name='data_sync'),
    path('route-sync/', RouteSyncView.as_view(), name='route_sync'),
]
