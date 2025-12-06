from django.db import models
from django.contrib.auth.models import User

class Badge(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=50, help_text="Bootstrap icon class or emoji")
    points_required = models.IntegerField(default=0)
    
    def __str__(self):
        return self.name

class UserPoints(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='gamification_points')
    total_points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)
    
    def add_points(self, points):
        self.total_points += points
        self.check_level_up()
        self.save()
        
    def check_level_up(self):
        # Simple logic: Level up every 100 points
        new_level = (self.total_points // 100) + 1
        if new_level > self.level:
            self.level = new_level
            # Could trigger notification here

    def __str__(self):
        return f"{self.user.username} - {self.total_points} pts"

class UserBadge(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'badge')
    
    def __str__(self):
        return f"{self.user.username} earned {self.badge.name}"
