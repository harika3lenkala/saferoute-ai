from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from trips.models import Trip
from safety.models import IncidentHotspot
from gamification.models import UserPoints, UserBadge
from .weather import WeatherService
from django.db.models import Avg, Count
from datetime import timedelta
from django.utils import timezone
import json

def home(request):
    return render(request, 'core/home.html')

@login_required
def dashboard(request):
    # Trip Stats
    trips = Trip.objects.filter(user=request.user)
    total_trips = trips.count()
    total_distance = 0 # Calculate from trips if distance field exists
    avg_safety = 85 # Mock for now, or calculate from trip safety scores
    
    # Recent Trips
    recent_trips = trips.order_by('-start_time')[:5]
    
    # Gamification
    points, _ = UserPoints.objects.get_or_create(user=request.user)
    badges = UserBadge.objects.filter(user=request.user)
    
    # Weather (Default to New Delhi for dashboard)
    weather = WeatherService.get_weather(28.6139, 77.2090)
    
    context = {
        'total_trips': total_trips,
        'avg_safety': avg_safety,
        'recent_trips': recent_trips,
        'points': points,
        'badges': badges,
        'weather': weather
    }
    return render(request, 'core/dashboard.html', context)

@login_required
def safety_tips(request):
    """Simple page showing safety tips."""
    return render(request, 'core/safety_tips.html')

@login_required
def settings(request):
    """User settings page."""
    return render(request, 'core/settings.html')

@user_passes_test(lambda u: u.is_superuser)
def admin_dashboard(request):
    """Custom admin dashboard with analytics."""
    # Key Metrics
    total_users = User.objects.count()
    active_trips = Trip.objects.filter(status='ongoing').count()
    total_incidents = IncidentHotspot.objects.count()
    avg_safety_score = Trip.objects.aggregate(Avg('rating__perceived_safety_score'))['rating__perceived_safety_score__avg']
    
    # Recent Activity
    recent_trips = Trip.objects.select_related('user').order_by('-start_time')[:5]
    
    # Chart Data: Trips over last 7 days
    today = timezone.now().date()
    last_7_days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    trip_dates = [d.strftime('%Y-%m-%d') for d in last_7_days]
    trip_counts = []
    for d in last_7_days:
        count = Trip.objects.filter(start_time__date=d).count()
        trip_counts.append(count)
        
    # Chart Data: Incident Types
    incidents = IncidentHotspot.objects.values('type').annotate(count=Count('id'))
    incident_types = [i['type'] for i in incidents]
    incident_counts = [i['count'] for i in incidents]
    
    context = {
        'total_users': total_users,
        'active_trips': active_trips,
        'total_incidents': total_incidents,
        'avg_safety_score': round(avg_safety_score, 1) if avg_safety_score else 0,
        'recent_trips': recent_trips,
        'trip_dates': json.dumps(trip_dates),
        'trip_counts': json.dumps(trip_counts),
        'incident_types': json.dumps(incident_types),
        'incident_counts': json.dumps(incident_counts),
    }
    return render(request, 'core/admin_dashboard.html', context)
