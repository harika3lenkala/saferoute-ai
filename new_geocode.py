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
