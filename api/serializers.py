from rest_framework import serializers
from accounts.models import UserProfile, EmergencyContact
from safety.models import IncidentHotspot, SafeZone, SafetyTip
from routes.models import Route, RouteSafetyScore

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['full_name', 'phone_number', 'gender', 'primary_location', 'is_visible_to_others', 'reputation_score', 'last_updated']
        read_only_fields = ['last_updated', 'reputation_score']

class EmergencyContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmergencyContact
        fields = ['id', 'name', 'phone_number', 'relationship', 'preferred_method', 'last_updated']
        read_only_fields = ['last_updated']

class IncidentHotspotSerializer(serializers.ModelSerializer):
    class Meta:
        model = IncidentHotspot
        fields = ['id', 'lat', 'lng', 'severity', 'type', 'description', 'reported_at', 'verified', 'last_updated']

class SafeZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = SafeZone
        fields = ['id', 'name', 'type', 'lat', 'lng', 'description', 'notes', 'last_updated']

class SafetyTipSerializer(serializers.ModelSerializer):
    class Meta:
        model = SafetyTip
        fields = ['id', 'title', 'content', 'category', 'priority', 'last_updated']

class RouteSafetyScoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = RouteSafetyScore
        fields = ['score', 'label', 'details', 'calculated_at']

class RouteSerializer(serializers.ModelSerializer):
    safety_score = RouteSafetyScoreSerializer(read_only=True)
    
    class Meta:
        model = Route
        fields = ['id', 'name', 'origin', 'destination', 'geometry', 'base_distance', 'estimated_time', 'created_at', 'last_updated', 'safety_score']
