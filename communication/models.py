from django.db import models
from django.contrib.auth.models import User
from trips.models import Trip

class ChatMessage(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    is_voice_note = models.BooleanField(default=False)
    voice_file = models.FileField(upload_to='voice_notes/', null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Message from {self.sender.username} at {self.timestamp}"

class ScheduledTrip(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='scheduled_trips')
    origin = models.CharField(max_length=255)
    destination = models.CharField(max_length=255)
    scheduled_time = models.DateTimeField()
    reminder_sent = models.BooleanField(default=False)
    recurring = models.CharField(max_length=20, choices=[('once', 'Once'), ('daily', 'Daily'), ('weekly', 'Weekly')], default='once')
    
    def __str__(self):
        return f"{self.origin} to {self.destination} at {self.scheduled_time}"
