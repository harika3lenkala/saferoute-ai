from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import Trip
from routes.models import Route
from .tracking import TripTracker
from core.notifications import NotificationService
import json

@login_required
def create_trip(request, route_id):
    route = get_object_or_404(Route, id=route_id)
    
    trip = Trip.objects.create(
        user=request.user,
        route=route,
        origin=route.origin,
        destination=route.destination,
        status='ongoing'
    )
    
    # Notify contacts
    NotificationService.send_alert(trip, 'START')
    
    return redirect('trip_detail', trip_id=trip.id)

@login_required
def trip_detail(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id, user=request.user)
    route_geometry = json.dumps(trip.route.geometry) if trip.route and trip.route.geometry else 'null'
    return render(request, 'trips/detail.html', {'trip': trip, 'route_geometry': route_geometry})

@csrf_exempt
@login_required
def update_location(request, trip_id):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            lat = float(data.get('lat'))
            lng = float(data.get('lng'))
            speed = float(data.get('speed', 0))
            
            tracker = TripTracker(trip_id)
            alerts = tracker.update_location(lat, lng, speed)
            
            if alerts:
                trip = Trip.objects.get(id=trip_id)
                for alert in alerts:
                    NotificationService.send_alert(trip, 'AUTO', alert)
            
            return JsonResponse({'status': 'ok', 'alerts': alerts})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=405)

@login_required
def my_trips(request):
    trips = Trip.objects.filter(user=request.user).order_by('-start_time')
    return render(request, 'trips/list.html', {'trips': trips})

@login_required
@login_required
def sos_trigger(request):
    # Get active trip if any
    active_trip = Trip.objects.filter(user=request.user, status='ongoing').first()
    
    lat = None
    lng = None
    
    if request.method == 'POST':
        lat = request.POST.get('lat')
        lng = request.POST.get('lng')

    if active_trip:
        active_trip.status = 'alert'
        if lat and lng:
            active_trip.last_known_lat = float(lat)
            active_trip.last_known_lng = float(lng)
            # Create a location update record too
            from .models import TripLocationUpdate
            TripLocationUpdate.objects.create(trip=active_trip, lat=lat, lng=lng)
            
        active_trip.save()
        NotificationService.send_alert(active_trip, 'SOS')
    else:
        # Create an emergency trip object
        active_trip = Trip.objects.create(
            user=request.user,
            origin="Unknown Location",
            destination="Emergency",
            status='alert',
            last_known_lat=float(lat) if lat else None,
            last_known_lng=float(lng) if lng else None
        )
        if lat and lng:
             # Create a location update record
            from .models import TripLocationUpdate
            TripLocationUpdate.objects.create(trip=active_trip, lat=lat, lng=lng)

        NotificationService.send_alert(active_trip, 'SOS')
        
    return render(request, 'trips/sos.html', {'trip': active_trip})

def public_track(request, slug):
    trip = get_object_or_404(Trip, shared_link_slug=slug)
    return render(request, 'trips/public_track.html', {'trip': trip})

@login_required
def rate_trip(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id, user=request.user)
    
    if request.method == 'POST':
        rating = int(request.POST.get('rating'))
        comment = request.POST.get('comment')
        safety_score = int(request.POST.get('safety_score'))
        
        TripRating.objects.create(
            trip=trip,
            rating=rating,
            comment=comment,
            perceived_safety_score=safety_score
        )
        
        trip.status = 'completed'
        trip.save()
        
        # Award points for completing a trip and rating it
        from gamification.models import UserPoints
        points, _ = UserPoints.objects.get_or_create(user=request.user)
        points.add_points(50) # 50 points for safe trip + rating
        
        return redirect('dashboard')
        
    return render(request, 'trips/rate.html', {'trip': trip})

from .models import Trip, TripRating

# ... (omitted)

@login_required
def get_nearby_users(request):
    """
    Return distinct active users nearby for 'Safety in Numbers'
    """
    try:
        lat = float(request.GET.get('lat', 0))
        lng = float(request.GET.get('lng', 0))
        
        # Radius ~ 2-3km (approx 0.02 degrees)
        # Filter active trips of OTHER users who have 'is_visible_to_others' enabled
        # Note: We need to access UserProfile from Trip -> User -> UserProfile
        
        nearby_trips = Trip.objects.filter(
            status='ongoing',
            last_known_lat__range=(lat-0.03, lat+0.03),
            last_known_lng__range=(lng-0.03, lng+0.03)
        ).exclude(user=request.user)
        
        users_data = []
        for t in nearby_trips:
            # Check visibility preference
            if hasattr(t.user, 'profile') and t.user.profile.is_visible_to_others:
                users_data.append({
                    'lat': t.last_known_lat,
                    'lng': t.last_known_lng,
                })
        
        return JsonResponse({'users': users_data})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

def get_trip_status(request, slug):
    trip = get_object_or_404(Trip, shared_link_slug=slug)
    
    data = {
        'lat': trip.last_known_lat,
        'lng': trip.last_known_lng,
        'status': trip.status,
        'last_updated': trip.location_updates.last().timestamp.strftime('%H:%M:%S') if trip.location_updates.exists() else None
    }
    return JsonResponse(data)
