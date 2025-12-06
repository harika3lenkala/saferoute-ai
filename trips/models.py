from django.db import models
from django.contrib.auth.models import User
from routes.models import Route
import uuid

class Trip(models.Model):
    STATUS_CHOICES = [
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('alert', 'Alert'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trips')
    route = models.ForeignKey(Route, on_delete=models.SET_NULL, null=True, blank=True)
    origin = models.CharField(max_length=255)
    destination = models.CharField(max_length=255)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ongoing')
    last_known_lat = models.FloatField(null=True, blank=True)
    last_known_lng = models.FloatField(null=True, blank=True)
    shared_link_slug = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    
    # Safety & Tracking Fields
    geofence_enabled = models.BooleanField(default=True)
    geofence_radius = models.IntegerField(default=500, help_text="Radius in meters")
    check_in_interval = models.IntegerField(default=15, help_text="Minutes between check-ins")
    last_check_in = models.DateTimeField(null=True, blank=True)
    deviation_alerts_count = models.IntegerField(default=0)
    is_delayed = models.BooleanField(default=False)
    
    # Speed Monitoring
    avg_speed = models.FloatField(null=True, blank=True, help_text="km/h")
    max_speed = models.FloatField(null=True, blank=True, help_text="km/h")
    stopped_duration = models.IntegerField(default=0, help_text="Minutes stopped unexpectedly")

    def __str__(self):
        return f"Trip {self.id} by {self.user.username} ({self.status})"

class TripLocationUpdate(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='location_updates')
    timestamp = models.DateTimeField(auto_now_add=True)
    lat = models.FloatField()
    lng = models.FloatField()

    def __str__(self):
        return f"{self.trip.id} @ {self.timestamp}"

class TripRating(models.Model):
    trip = models.OneToOneField(Trip, on_delete=models.CASCADE, related_name='rating')
    rating = models.IntegerField(help_text="1-5 stars")
    comment = models.TextField(blank=True)
    perceived_safety_score = models.IntegerField(help_text="0-100 User subjective score", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Rating {self.rating} for Trip {self.trip.id}"
