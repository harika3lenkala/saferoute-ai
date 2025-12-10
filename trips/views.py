from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import Trip
from routes.models import Route
from .tracking import TripTracker
from core.notifications import NotificationService
import json
import datetime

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
def sos_trigger(request):
    # Get active trip if any
    active_trip = Trip.objects.filter(user=request.user, status='ongoing').first()
    
    lat = None
    lng = None
    
    if request.method == 'POST':
        lat = request.POST.get('lat')
        lng = request.POST.get('lng')

        if not active_trip:
            # Create a dedicated emergency trip if none exists
            active_trip = Trip.objects.create(
                user=request.user,
                origin="Panic Button (No Active Trip)",
                destination="Assistance Requested",
                status='alert'
            )
        else:
            active_trip.status = 'alert'
            
        if lat and lng:
            try:
                active_trip.last_known_lat = float(lat)
                active_trip.last_known_lng = float(lng)
                active_trip.save()
            except ValueError:
                pass # Ignore invalid float conversion

        # Pass location to notification service
        NotificationService.send_alert(active_trip, 'SOS', lat=lat, lng=lng)
        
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

@login_required
def follow_me_setup(request):
    if request.method == 'POST':
        try:
            duration = int(request.POST.get('custom_duration') or request.POST.get('duration'))
        except ValueError:
            duration = 15 # Default
            
        # Create a "Follow Me" trip
        trip = Trip.objects.create(
            user=request.user,
            origin="Follow Me Session",
            destination="Monitoring Active",
            status='ongoing',
            check_in_interval=duration
        )
        
        # Notify (Optional start alert)
        NotificationService.send_alert(trip, 'START')
        
        return redirect('follow_me_active', trip_id=trip.id)
        
    return render(request, 'trips/follow_me_setup.html')

@login_required
def follow_me_active(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id, user=request.user)
    if trip.status != 'ongoing':
        return redirect('dashboard')
        
    return render(request, 'trips/follow_me_active.html', {'trip': trip})

@csrf_exempt
@login_required
def follow_me_checkin(request, trip_id):
    if request.method == 'POST':
        trip = get_object_or_404(Trip, id=trip_id, user=request.user)
        trip.last_check_in = datetime.datetime.now()
        trip.save()
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'error': 'Invalid method'}, status=405)

@login_required
def follow_me_end(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id, user=request.user)
    trip.status = 'completed'
    trip.end_time = datetime.datetime.now()
    trip.save()
    NotificationService.send_alert(trip, 'COMPLETED')
    return redirect('dashboard')

@login_required
def emergency_alarm(request):
    if request.method == 'POST':
        # Create a dummy trip context for the alert if one doesn't exist
        # Or better, fetch the active trip
        active_trip = Trip.objects.filter(user=request.user, status='ongoing').first()
        
        if not active_trip:
             # Create emergency trip container
            active_trip = Trip.objects.create(
                user=request.user,
                origin="Emergency Alarm",
                destination="Assistance Requested",
                status='alert'
            )
            
        lat = request.POST.get('lat')
        lng = request.POST.get('lng')
        
        NotificationService.send_alert(active_trip, 'ALARM', lat=lat, lng=lng)
        return JsonResponse({'status': 'ok'})
        
    return render(request, 'trips/alarm.html')

@login_required
def share_trip(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id, user=request.user)
    try:
        # Use a custom alert type 'SHARE'
        NotificationService.send_alert(trip, 'SHARE')
        return JsonResponse({'status': 'ok', 'message': 'Live location shared with emergency contacts.'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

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
