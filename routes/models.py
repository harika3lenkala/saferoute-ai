from django.db import models

class Route(models.Model):
    name = models.CharField(max_length=255, blank=True)
    origin = models.CharField(max_length=255)
    destination = models.CharField(max_length=255)
    geometry = models.JSONField(help_text="GeoJSON or Polyline data")
    base_distance = models.FloatField(help_text="Distance in km")
    estimated_time = models.IntegerField(help_text="Time in minutes")
    created_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.origin} to {self.destination} ({self.base_distance}km)"

class RouteSafetyScore(models.Model):
    route = models.OneToOneField(Route, on_delete=models.CASCADE, related_name='safety_score')
    score = models.FloatField(help_text="0-100 Safety Score")
    label = models.CharField(max_length=50, help_text="Very Safe, Moderate, Risky")
    calculated_at = models.DateTimeField(auto_now_add=True)
    details = models.JSONField(default=dict, help_text="Breakdown of score factors")

    def __str__(self):
        return f"Score {self.score} for Route {self.route.id}"
