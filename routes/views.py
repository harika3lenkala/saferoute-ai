from django.shortcuts import render
from django.http import JsonResponse
import random

def start_trip_form(request):
    return render(request, 'routes/start_trip.html')

def suggest_routes(request):
    # Mocking route suggestion logic
    # In a real app, this would call a routing API (OSRM/Google) and then apply safety scoring
    
    origin = request.GET.get('origin')
    destination = request.GET.get('destination')
    
    # Mock data
    routes = [
        {
            'id': 1,
            'name': 'Main Road Route',
            'time': '15 mins',
            'distance': '5.2 km',
            'safety_score': 95,
            'safety_label': 'Very Safe',
            'color': 'green'
        },
        {
            'id': 2,
            'name': 'Shortest Route',
            'time': '12 mins',
            'distance': '4.8 km',
            'safety_score': 70,
            'safety_label': 'Moderate',
            'color': 'orange'
        },
        {
            'id': 3,
            'name': 'Back Alley Route',
            'time': '10 mins',
            'distance': '4.5 km',
            'safety_score': 45,
            'safety_label': 'Risky',
            'color': 'red'
        }
    ]
    
    return JsonResponse({'routes': routes})
