from django.urls import path
from . import views

urlpatterns = [
    path('report/', views.report_incident, name='report_incident'),
    path('api/heatmap/', views.get_heatmap_data, name='heatmap_data'),
    path('api/map-layers/', views.get_map_layers, name='map_layers'),
    path('verify/', views.verify_list, name='verify_list'),
    path('verify/<int:report_id>/<str:action>/', views.verify_action, name='verify_action'),
    path('tips/', views.safety_tips, name='safety_tips'),
]
