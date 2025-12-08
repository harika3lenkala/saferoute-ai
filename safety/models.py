from django.db import models
from django.contrib.auth.models import User

class IncidentHotspot(models.Model):
    SEVERITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
        ('Critical', 'Critical'),
    ]
    lat = models.FloatField()
    lng = models.FloatField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    type = models.CharField(max_length=100, help_text="Type of incident (e.g., Harassment, Theft)")
    description = models.TextField(blank=True)
    reported_at = models.DateTimeField(auto_now_add=True)
    verified = models.BooleanField(default=False)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.type} ({self.severity}) at {self.lat}, {self.lng}"

class SafeZone(models.Model):
    TYPE_CHOICES = [
        ('Police Station', 'Police Station'),
        ('Hospital', 'Hospital'),
        ('Public Area', 'Public Area'),
        ('Other', 'Other'),
    ]
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    lat = models.FloatField()
    lng = models.FloatField()
    description = models.TextField(blank=True)
    notes = models.TextField(blank=True, help_text="Operational hours, etc.")
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.type})"

class SafetyTip(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    category = models.CharField(max_length=100, default='General')
    priority = models.IntegerField(default=0, help_text="Higher number means higher priority")
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class UserIncidentReport(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Verified', 'Verified'),
        ('Rejected', 'Rejected'),
    ]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    lat = models.FloatField()
    lng = models.FloatField()
    type = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='incidents/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Report by {self.user} - {self.type}"
