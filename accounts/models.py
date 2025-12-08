from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    GENDER_CHOICES = [
        ('Female', 'Female'),
        ('Male', 'Male'),
        ('Other', 'Other'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Female')
    primary_location = models.CharField(max_length=255, blank=True, help_text="City or Area")
    is_visible_to_others = models.BooleanField(default=False, help_text="Allow nearby users to see your location")
    reputation_score = models.IntegerField(default=0, help_text="Score based on verified reports and safe trips")
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.full_name}"

class EmergencyContact(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='emergency_contacts')
    name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20)
    relationship = models.CharField(max_length=50, blank=True)
    preferred_method = models.CharField(max_length=20, default='SMS', choices=[('SMS', 'SMS'), ('Call', 'Call'), ('Email', 'Email')])
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.relationship}) for {self.user.username}"
