from django.shortcuts import render
from django.http import JsonResponse
import requests
import random
import joblib
import os
import math
import pandas as pd
from django.conf import settings
from safety.models import IncidentHotspot
from .models import Route, RouteSafetyScore
import datetime

def start_trip_form(request):
    return render(request, 'routes/start_trip.html')

# Load ML Model
try:
    MODEL_PATH = os.path.join(settings.BASE_DIR, 'ml', 'model.joblib')
    safety_model = joblib.load(MODEL_PATH)
except (FileNotFoundError, IndexError, ValueError):
    print("ML Model not found or invalid, using fallback scoring.")
    safety_model = None

def calculate_route_features(geometry):
    """
    Analyze route geometry to extract features for ML model.
    """
    coordinates = geometry.get('coordinates', [])
    if not coordinates:
        return pd.DataFrame([[0, 5, 5]], columns=['crime_rate', 'lighting', 'foot_traffic'])
    
    # Simple sampling: Check incidents near start, middle, end
    points_to_check = [coordinates[0], coordinates[len(coordinates)//2], coordinates[-1]]
    total_incidents = 0
    
    # 1. Calculate 'crime_rate' from IncidentHotspots (within 500m)
    # Note: OSRM uses [lon, lat], DB uses lat, lng
    for pt in points_to_check:
        lon, lat = pt
        # Count incidents within ~500m (approx 0.0045 deg)
        nearby = IncidentHotspot.objects.filter(
            lat__range=(lat-0.005, lat+0.005),
            lng__range=(lon-0.005, lon+0.005)
        ).count()
        total_incidents += nearby
    
    crime_rate = min(total_incidents * 2, 10) # Scale to 0-10
    
    # 2. Simulate 'lighting' based on time of day
    hour = datetime.datetime.now().hour
    if 6 <= hour <= 18:
        lighting = 8 # Day
    elif 18 < hour <= 22:
        lighting = 6 # Evening
    else:
        lighting = 3 # Night
        
    # 3. Simulate 'foot_traffic' (Random variation for demo)
    foot_traffic = random.randint(1, 10)
    
    return pd.DataFrame([[crime_rate, lighting, foot_traffic]], columns=['crime_rate', 'lighting', 'foot_traffic'])

def geocode(query):
    """Convert address to coordinates using Nominatim API"""
    try:
        url = f"https://nominatim.openstreetmap.org/search?q={query}&format=json&limit=1"
        headers = {'User-Agent': 'SafeRouteAI/1.0'}
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200 and response.json():
            data = response.json()[0]
            return float(data['lat']), float(data['lon'])
    except Exception as e:
        print(f"Geocoding error: {e}")
    return None, None

def get_osrm_route(start_coords, end_coords, profile='walking'):
    """Get route from OSRM API"""
    try:
        # OSRM expects lon,lat
        start_str = f"{start_coords[1]},{start_coords[0]}"
        end_str = f"{end_coords[1]},{end_coords[0]}"
        url = f"http://router.project-osrm.org/route/v1/{profile}/{start_str};{end_str}?overview=full&geometries=geojson&alternatives=true"
        
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Routing error: {e}")
    return None

def get_mock_routes(start_lat, start_lon, end_lat, end_lon):
    """Return mock routes if API fails"""
    return [
        {
            'id': 1,
            'name': 'Safe Route (Mock)',
            'time': '15 mins',
            'distance': '1.2 km',
            'safety_score': 95,
            'safety_label': 'Very Safe',
            'color': 'green',
            'geometry': {'type': 'LineString', 'coordinates': [[start_lon, start_lat], [end_lon, end_lat]]},
            'start_point': [start_lat, start_lon],
            'end_point': [end_lat, end_lon],
            'safety_score_value': 95,
            'safety_label_text': 'Very Safe'
        },
        {
            'id': 2,
            'name': 'Fastest Route (Mock)',
            'time': '10 mins',
            'distance': '1.0 km',
            'safety_score': 70,
            'safety_label': 'Moderate',
            'color': 'orange',
            'geometry': {'type': 'LineString', 'coordinates': [[start_lon, start_lat], [end_lon, end_lat]]},
            'start_point': [start_lat, start_lon],
            'end_point': [end_lat, end_lon],
             'safety_score_value': 70,
            'safety_label_text': 'Moderate'
        }
    ]

def suggest_routes(request):
    origin_query = request.GET.get('origin')
    dest_query = request.GET.get('destination')
    
    if not origin_query or not dest_query:
        return JsonResponse({'error': 'Missing origin or destination'}, status=400)
    
    # Geocode locations
    start_lat, start_lon = geocode(origin_query)
    end_lat, end_lon = geocode(dest_query)
    
    if not start_lat or not end_lat:
        # Fallback Mock Logic
        start_lat, start_lon = 28.6139, 77.2090
        end_lat, end_lon = 28.5562, 77.1000
    
    # Get routes from OSRM
    route_data = get_osrm_route((start_lat, start_lon), (end_lat, end_lon))
    
    routes = []
    
    if route_data and 'routes' in route_data:
        for i, osrm_route in enumerate(route_data['routes']):
            # --- ML SCORING LOGIC ---
            safety_score = 70 # Default
            label = 'Moderate'
            color = 'orange'
            
            if safety_model:
                try:
                    features = calculate_route_features(osrm_route['geometry'])
                    # Model predicts label (0=Risky, 1=Safe)
                    # We want a probability/score
                    prediction = safety_model.predict_proba(features)[0]
                    # Assuming class 1 is Safe. Check model classes order if needed.
                    # Usually classes_ is [0, 1] (sorted)
                    safety_score = int(prediction[1] * 100)
                except Exception as e:
                    print(f"ML Prediction failed: {e}")
                    safety_score = 95 - (i * 20) # Fallback
            else:
                 safety_score = 95 - (i * 20) # Fallback without model
            
            # Determine Label
            if safety_score >= 80:
                label, color = 'Very Safe', 'green'
            elif safety_score >= 50:
                label, color = 'Moderate', 'orange'
            else:
                label, color = 'Risky', 'red'
            
            # Save to DB
            distance_km = round(osrm_route['distance']/1000, 2)
            time_mins = round(osrm_route['duration']/60)
            
            route_obj = Route.objects.create(
                name=f"Route {i+1}",
                origin=origin_query,
                destination=dest_query,
                geometry=osrm_route['geometry'],
                base_distance=distance_km,
                estimated_time=time_mins
            )
            
            RouteSafetyScore.objects.create(
                route=route_obj,
                score=safety_score,
                label=label
            )
            
            routes.append({
                'id': route_obj.id,
                'name': f"Route {i + 1} ({distance_km} km)",
                'time': f"{time_mins} mins",
                'distance': f"{distance_km} km",
                'safety_score': safety_score,
                'safety_label': label,
                'color': color,
                'geometry': osrm_route['geometry'],
                'start_point': [start_lat, start_lon],
                'end_point': [end_lat, end_lon]
            })
    else:
        # Fallback to mock routes
        mock_data = get_mock_routes(start_lat, start_lon, end_lat, end_lon)
        for m in mock_data:
            route_obj = Route.objects.create(
                name=m['name'], origin=origin_query, destination=dest_query,
                geometry=m['geometry'], base_distance=1.2, estimated_time=15
            )
            RouteSafetyScore.objects.create(route=route_obj, score=m['safety_score_value'], label=m['safety_label_text'])
            m['id'] = route_obj.id
            routes.append(m)
    
    return JsonResponse({'routes': routes})
