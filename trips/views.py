from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Trip
from routes.models import Route
from django.http import JsonResponse
import uuid

@login_required
def create_trip(request, route_id):
    # Mock creation logic
    # In real app, fetch Route object by ID
    trip = Trip.objects.create(
        user=request.user,
        origin="Mock Origin",
        destination="Mock Destination",
        status='ongoing'
    )
    return redirect('trip_detail', trip_id=trip.id)

@login_required
def trip_detail(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id, user=request.user)
    return render(request, 'trips/detail.html', {'trip': trip})

@login_required
def my_trips(request):
    trips = Trip.objects.filter(user=request.user).order_by('-start_time')
    return render(request, 'trips/list.html', {'trips': trips})

@login_required
def sos_trigger(request):
    # Logic to send SMS/Email would go here
    # For now, just create an alert trip or update status
    return render(request, 'trips/sos.html')

def public_track(request, slug):
    trip = get_object_or_404(Trip, shared_link_slug=slug)
    return render(request, 'trips/public_track.html', {'trip': trip})
