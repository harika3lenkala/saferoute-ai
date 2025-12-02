from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('routes/', include('routes.urls')),
    path('trips/', include('trips.urls')),
    path('safety/', include('safety.urls')),
]
