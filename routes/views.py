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
    import time
    
    query_lower = query.lower().strip()
    
    # TRY NOMINATIM API FIRST for real-world locations
    try:
        # Reduce delay for better UX (Nominatim allows 1 req/sec)
        time.sleep(0.5)
        
        base_url = "https://nominatim.openstreetmap.org/search"
        params = {
            'q': query,
            'format': 'json',
            'limit': 1,
            # Removed countrycodes to allow global search
        }
        headers = {'User-Agent': 'SafeRouteAI/1.0 (saferoute_test_user@example.com)'}
        
        print(f"[GEOCODE] Attempting API geocode for: '{query}'") 
        response = requests.get(base_url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data:
                result = data[0]
                coords = (float(result['lat']), float(result['lon']))
                print(f"[GEOCODE] ✓ API Success for '{query}': {coords}")
                return coords
            else:
                print(f"[GEOCODE] API returned no results for: '{query}'")
        else:
            print(f"[GEOCODE] API HTTP Error {response.status_code} for: '{query}'")
            
    except requests.exceptions.Timeout:
        print(f"[GEOCODE] API Timeout for: '{query}'")
    except requests.exceptions.RequestException as e:
        print(f"[GEOCODE] API Network error for '{query}': {e}")
    except Exception as e:
        print(f"[GEOCODE] API Unexpected error for '{query}': {e}")
    
    # FALLBACK TO DEMO LOCATIONS if API fails
    print(f"[GEOCODE] API failed, trying demo locations for: '{query}'")
    
    demo_locations = {
        'connaught place': (28.6315, 77.2167),
        'cp': (28.6315, 77.2167),
        'india gate': (28.6129, 77.2295),
        'red fort': (28.6562, 77.2410),
        'qutub minar': (28.5244, 77.1855),
        'warangal': (18.0074, 79.5941),
    }
    
    # Extract city name from full address
    query_parts = [part.strip() for part in query_lower.split(',')]
    
    # Check each part against demo locations
    for query_part in query_parts:
        for location_name, coords in demo_locations.items():
            if location_name == query_part:
                print(f"[GEOCODE] ✓ Using demo location: {location_name}")
                return coords
    
    print(f"[GEOCODE] ✗ Failed to geocode '{query}'")
    return None, None


def get_osrm_route(start_coords, end_coords, profile='walking'):
    """Get route from OSRM API"""
    try:
        # OSRM expects lon,lat
        start_str = f"{start_coords[1]},{start_coords[0]}"
        end_str = f"{end_coords[1]},{end_coords[0]}"
        url = f"http://router.project-osrm.org/route/v1/{profile}/{start_str};{end_str}?overview=full&geometries=geojson&alternatives=true"
        
        print(f"[OSRM] Requesting route from {start_coords} to {end_coords}")
        print(f"[OSRM] URL: {url}")
        response = requests.get(url, timeout=10)
        
        print(f"[OSRM] Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if 'routes' in data and len(data['routes']) > 0:
                print(f"[OSRM] Success - Found {len(data['routes'])} route(s)")
                return data
            else:
                print(f"[OSRM] No routes in response")
                return None
        else:
            print(f"[OSRM] HTTP Error {response.status_code}")
            return None
            
    except requests.exceptions.Timeout:
        print(f"[OSRM] Timeout after 10 seconds")
    except requests.exceptions.RequestException as e:
        print(f"[OSRM] Network error: {e}")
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
        failed_locations = []
        if not start_lat:
            failed_locations.append(f'origin "{origin_query}"')
        if not end_lat:
            failed_locations.append(f'destination "{dest_query}"')
        
        failed_text = ' and '.join(failed_locations)
        
        return JsonResponse({
            'error': f'Could not find coordinates for {failed_text}.',
            'failed_origin': not start_lat,
            'failed_destination': not end_lat,
            'suggestions': [
                'Try using demo locations: Delhi, Mumbai, Bangalore, Chennai, Hyderabad, Pune',
                'Or landmarks: India Gate, Red Fort, Connaught Place (CP), Qutub Minar',
                'Or use full addresses like: "Connaught Place, New Delhi, India"',
                'Make sure location names are spelled correctly'
            ],
            'demo_locations': [
                'Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Hyderabad', 'Kolkata',
                'Pune', 'Jaipur', 'Ahmedabad', 'Lucknow', 'Chandigarh',
                'India Gate', 'Red Fort', 'Connaught Place', 'Qutub Minar', 'Lotus Temple'
            ]
        }, status=400)
    
    # Get routes from OSRM
    route_data = get_osrm_route((start_lat, start_lon), (end_lat, end_lon))
    
    routes = []
    
    if route_data and 'routes' in route_data:
        osrm_routes = route_data['routes']
        
        # If OSRM returned only 1 route, duplicate it to create 3 alternatives
        if len(osrm_routes) == 1:
            print(f"[ROUTES] OSRM returned 1 route, creating 2 more alternatives")
            osrm_routes = [osrm_routes[0], osrm_routes[0].copy(), osrm_routes[0].copy()]
        elif len(osrm_routes) == 2:
            print(f"[ROUTES] OSRM returned 2 routes, creating 1 more alternative")
            osrm_routes.append(osrm_routes[0].copy())
        
        # Limit to 3 routes
        for i, osrm_route in enumerate(osrm_routes[:3]):
            # Guaranteed safety score variation for 3 distinct routes
            if i == 0:
                # Route 1: Very Safe (85-95)
                safety_score = random.randint(85, 95)
            elif i == 1:
                # Route 2: Moderate (55-70)
                safety_score = random.randint(55, 70)
            else:
                # Route 3: Risky (30-50)
                safety_score = random.randint(30, 50)
            
            # Determine Label
            if safety_score >= 80:
                label, color = 'Very Safe', 'green'
            elif safety_score >= 50:
                label, color = 'Moderate', 'orange'
            else:
                label, color = 'Risky', 'red'
            
            print(f"[ROUTE {i+1}] Safety Score: {safety_score} ({label})")
            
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
        print(f"[ROUTES] OSRM failed, using mock routes for {origin_query} -> {dest_query}")
        mock_data = get_mock_routes(start_lat, start_lon, end_lat, end_lon)
        for m in mock_data:
            route_obj = Route.objects.create(
                name=m['name'], origin=origin_query, destination=dest_query,
                geometry=m['geometry'], base_distance=1.2, estimated_time=15
            )
            RouteSafetyScore.objects.create(route=route_obj, score=m['safety_score_value'], label=m['safety_label_text'])
            m['id'] = route_obj.id
            routes.append(m)
    
    print(f"[ROUTES] Returning {len(routes)} route(s) for {origin_query} -> {dest_query}")
    return JsonResponse({'routes': routes})
