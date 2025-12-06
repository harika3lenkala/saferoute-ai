from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import ScheduledTrip, ChatMessage
from trips.models import Trip
import json
from django.views.decorators.csrf import csrf_exempt

@login_required
def scheduled_trips_list(request):
    trips = ScheduledTrip.objects.filter(user=request.user).order_by('scheduled_time')
    return render(request, 'communication/scheduled_trips.html', {'trips': trips})

@login_required
def create_scheduled_trip(request):
    if request.method == 'POST':
        origin = request.POST.get('origin')
        destination = request.POST.get('destination')
        time = request.POST.get('scheduled_time')
        
        ScheduledTrip.objects.create(
            user=request.user,
            origin=origin,
            destination=destination,
            scheduled_time=time
        )
        return redirect('scheduled_trips')
    return render(request, 'communication/create_schedule.html')

@login_required
def chat_view(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id)
    # Ensure user is part of trip or an emergency contact (simplified for now)
    return render(request, 'communication/chat.html', {'trip': trip})

@login_required
def get_messages(request, trip_id):
    messages = ChatMessage.objects.filter(trip_id=trip_id).order_by('timestamp')
    data = [{
        'sender': msg.sender.username,
        'content': msg.content,
        'timestamp': msg.timestamp.strftime('%H:%M'),
        'is_me': msg.sender == request.user
    } for msg in messages]
    return JsonResponse({'messages': data})

@csrf_exempt
@login_required
def send_message(request, trip_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        content = data.get('content')
        trip = get_object_or_404(Trip, id=trip_id)
        
        ChatMessage.objects.create(
            trip=trip,
            sender=request.user,
            content=content
        )
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'error': 'Invalid method'}, status=400)
