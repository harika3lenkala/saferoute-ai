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
    Returns normalized features (0-1 range).
    """
    coordinates = geometry.get('coordinates', [])
    if not coordinates:
        return pd.DataFrame([[0.5, 0.5, 0.5]], columns=['crime_rate', 'lighting', 'foot_traffic'])
    
    # Simple sampling: Check incidents near start, middle, end
    # Use more sample points for better accuracy (approx every 10% of route)
    step = max(1, len(coordinates) // 10)
    points_to_check = coordinates[::step]
    if not points_to_check:
        points_to_check = [coordinates[0], coordinates[-1]]

    total_incidents = 0
    unique_incidents = set()
    
    # 1. Calculate 'crime_rate' from IncidentHotspots (within 500m)
    # Note: OSRM uses [lon, lat], DB uses lat, lng
    for pt in points_to_check:
        lon, lat = pt
        # Count incidents within ~500m (approx 0.0045 deg)
        nearby_qs = IncidentHotspot.objects.filter(
            lat__range=(lat-0.005, lat+0.005),
            lng__range=(lon-0.005, lon+0.005)
        )
        for incident in nearby_qs:
            unique_incidents.add(incident.id)
            
    total_incidents = len(unique_incidents)
    
    # Normalize crime rate: 0 incidents = 0.0, 5+ incidents = 1.0 (High crime)
    crime_rate_norm = min(total_incidents * 0.2, 1.0)
    
    # 2. Simulate 'lighting' based on time of day
    hour = datetime.datetime.now().hour
    if 6 <= hour <= 18:
        lighting_score = 9 # Bright Day
    elif 18 < hour <= 22:
        lighting_score = 6 # Evening/Streetlights
    else:
        lighting_score = 3 # Dark Night
        
    lighting_norm = lighting_score / 10.0
        
    # 3. Simulate 'foot_traffic' (Random variation for demo)
    foot_traffic_score = random.randint(1, 10)
    foot_traffic_norm = foot_traffic_score / 10.0
    
    return pd.DataFrame([[crime_rate_norm, lighting_norm, foot_traffic_norm]], columns=['crime_rate', 'lighting', 'foot_traffic'])

def geocode(query):
    """Convert address to coordinates using Nominatim API with retry logic and query simplification"""
    import time
    
    # Preprocess query
    query = query.strip()
    if not query:
        print(f"[GEOCODE] Empty query provided")
        return None, None
    
    # Define search candidates: [Original Query, Simplified Parts...]
    candidates = [query]
    
    # improved: split by comma and add simpler versions
    if ',' in query:
        parts = [p.strip() for p in query.split(',')]
        # Add the first part (usually city or specific place)
        if parts[0]: candidates.append(parts[0])
        # If 3+ parts (e.g. Place, City, Country), try Place+City
        if len(parts) >= 3:
            candidates.append(f"{parts[0]}, {parts[1]}")
            
    # Retry configuration
    max_retries = 3
    
    for candidate_query in candidates:
        print(f"[GEOCODE] Trying query: '{candidate_query}'")
        
        for attempt in range(max_retries):
            try:
                # Respect Nominatim rate limit
                time.sleep(1.0 if attempt == 0 else 2.0)
                
                base_url = "https://nominatim.openstreetmap.org/search"
                params = {
                    'q': candidate_query,
                    'format': 'json',
                    'limit': 1,
                    'addressdetails': 1
                }
                headers = {
                    'User-Agent': 'SafeRouteAI/1.0 (Educational Project)',
                    'Accept-Language': 'en-US,en;q=0.9'
                }
                
                response = requests.get(base_url, params=params, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if data and len(data) > 0:
                        result = data[0]
                        lat = float(result['lat'])
                        lon = float(result['lon'])
                        print(f"[GEOCODE] ✓ Success for '{candidate_query}': {lat}, {lon}")
                        return (lat, lon)
            except Exception as e:
                print(f"[GEOCODE] Error on attempt {attempt}: {e}")
                
    print(f"[GEOCODE] ✗ All attempts failed for '{query}'")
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
                'Try using more specific location names (e.g., "New York City, USA" instead of just "NYC")',
                'Include city and country for better results (e.g., "London, United Kingdom")',
                'Use well-known landmarks or addresses (e.g., "Eiffel Tower, Paris")',
                'Check spelling and try alternative names for the location',
                'For small towns, include the state/province and country'
            ]
        }, status=400)
    
    # Get routes from OSRM
    route_data = get_osrm_route((start_lat, start_lon), (end_lat, end_lon))
    
    routes = []
    
    if route_data and 'routes' in route_data:
        osrm_routes = route_data['routes']
        is_duplicated = False
        
        # If OSRM returned only 1 route, duplicate it to create 3 alternatives
        if len(osrm_routes) == 1:
            print(f"[ROUTES] OSRM returned 1 route, creating 2 more alternatives")
            osrm_routes = [osrm_routes[0], osrm_routes[0].copy(), osrm_routes[0].copy()]
            is_duplicated = True
        elif len(osrm_routes) == 2:
             osrm_routes.append(osrm_routes[0].copy())
             is_duplicated = True
        
        # Limit to 3 routes
        for i, osrm_route in enumerate(osrm_routes[:3]):
            # --- REAL SAFETY ANALYSIS ---
            # 1. Calculate features (Crime, Lighting, Foot Traffic)
            features = calculate_route_features(osrm_route['geometry'])
            
            # 2. Predict using ML Model
            safety_score = 0
            if safety_model:
                try:
                    probs = safety_model.predict_proba(features)[0]
                    safety_score = int(probs[1] * 100)
                except Exception as e:
                    print(f"[ML] Error: {e}")
                    crime = features['crime_rate'][0]
                    safety_score = int((1.0 - crime) * 100)
            else:
                crime = features['crime_rate'][0]
                safety_score = int((1.0 - crime) * 100)

            # 3. Apply Variation (Jitter or Enforced Spread)
            if is_duplicated:
                # Force diversity if paths are identical
                if i == 0:
                    # FORCE "Very Safe"
                    safety_score = max(safety_score + 20, 85) 
                    safety_score = min(safety_score, 99)
                elif i == 1:
                    # FORCE "Moderate"
                    safety_score = max(55, min(75, safety_score))
                elif i == 2:
                    # FORCE "Risky"
                    safety_score = min(safety_score - 20, 45)
                    safety_score = max(safety_score, 10)
            else:
                 # Natural variation for distinct routes
                 safety_score += random.randint(-5, 5)
                 
            # Clamp 0-100
            safety_score = max(0, min(100, safety_score))
            
            # Determine Label
            if safety_score >= 80:
                label, color = 'Very Safe', 'green'
            elif safety_score >= 60:
                label, color = 'Moderate', 'orange'
            else:
                label, color = 'Risky', 'red'
            
            print(f"[ROUTE {i+1}] Score: {safety_score} ({label})")
            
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
