from django.db import models
from django.contrib.auth.models import User
import uuid

class Guardian(models.Model):
    """Guardian/Trusted contact who can monitor user's safety"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='guardians')
    guardian_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='guarding', null=True, blank=True)
    guardian_email = models.EmailField(help_text="Email if guardian not registered")
    guardian_phone = models.CharField(max_length=20)
    guardian_name = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    invitation_code = models.UUIDField(default=uuid.uuid4, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.guardian_name} guards {self.user.username}"

class FollowMeSession(models.Model):
    """Timer-based tracking session"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='follow_sessions')
    duration_minutes = models.IntegerField(help_text="Duration in minutes")
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField()
    destination = models.CharField(max_length=255, blank=True)
    destination_lat = models.FloatField(null=True, blank=True)
    destination_lng = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    checked_in = models.BooleanField(default=False)
    alert_sent = models.BooleanField(default=False)
    shared_link = models.UUIDField(default=uuid.uuid4, unique=True)
    
    def __str__(self):
        return f"Follow {self.user.username} for {self.duration_minutes}min"

class FakeCall(models.Model):
    """Pre-configured fake call settings"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fake_calls')
    caller_name = models.CharField(max_length=255, default="Mom")
    caller_number = models.CharField(max_length=20, default="+1234567890")
    delay_seconds = models.IntegerField(default=5, help_text="Delay before call appears")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Fake call from {self.caller_name}"

class AlarmActivation(models.Model):
    """Log of alarm activations"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alarm_activations')
    activated_at = models.DateTimeField(auto_now_add=True)
    lat = models.FloatField(null=True, blank=True)
    lng = models.FloatField(null=True, blank=True)
    guardians_notified = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Alarm by {self.user.username} at {self.activated_at}"
