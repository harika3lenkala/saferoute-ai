from rest_framework import views, status, response, permissions
from rest_framework.decorators import api_view, permission_classes
from django.utils.dateparse import parse_datetime
from .serializers import (
    UserProfileSerializer, EmergencyContactSerializer,
    IncidentHotspotSerializer, SafeZoneSerializer,
    SafetyTipSerializer, RouteSerializer
)
from accounts.models import UserProfile, EmergencyContact
from safety.models import IncidentHotspot, SafeZone, SafetyTip
from routes.models import Route
from django.db.models import Q

class UserSyncView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        try:
            profile = user.profile
        except UserProfile.DoesNotExist:
            return response.Response({"error": "Profile not found"}, status=404)
        
        contacts = user.emergency_contacts.all()
        
        profile_data = UserProfileSerializer(profile).data
        contacts_data = EmergencyContactSerializer(contacts, many=True).data
        
        return response.Response({
            "profile": profile_data,
            "contacts": contacts_data
        })

    def post(self, request):
        # Handle upstream sync if needed
        return response.Response({"status": "received"}, status=200)

class DataSyncView(views.APIView):
    """
    Generic sync endpoint for read-only data (Hotspots, Zones, Tips)
    Query Params: last_updated (ISO 8601)
    """
    def get(self, request):
        last_updated_param = request.query_params.get('last_updated')
        last_updated = parse_datetime(last_updated_param) if last_updated_param else None
        
        hotspots = IncidentHotspot.objects.all()
        safe_zones = SafeZone.objects.all()
        tips = SafetyTip.objects.all()
        
        if last_updated:
            hotspots = hotspots.filter(last_updated__gt=last_updated)
            safe_zones = safe_zones.filter(last_updated__gt=last_updated)
            tips = tips.filter(last_updated__gt=last_updated)
            
        return response.Response({
            "hotspots": IncidentHotspotSerializer(hotspots, many=True).data,
            "safe_zones": SafeZoneSerializer(safe_zones, many=True).data,
            "safety_tips": SafetyTipSerializer(tips, many=True).data,
            "server_time": "TODO: Return server timestamp"
        })

class RouteSyncView(views.APIView):
    def get(self, request):
        # For offline caching, send a batch of popular or recent routes
        # Or filter by region if implemented
        routes = Route.objects.all()[:50] # Limit to 50 for now
        return response.Response(RouteSerializer(routes, many=True).data)
