import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saferoute_ai.settings')
django.setup()

from safety.models import IncidentHotspot

cities = [
    {"name": "Mumbai", "lat": 19.0760, "lng": 72.8777},
    {"name": "Bangalore", "lat": 12.9716, "lng": 77.5946},
    {"name": "New York", "lat": 40.7128, "lng": -74.0060},
    {"name": "London", "lat": 51.5074, "lng": -0.1278},
    {"name": "San Francisco", "lat": 37.7749, "lng": -122.4194},
    {"name": "Sydney", "lat": -33.8688, "lng": 151.2093},
    {"name": "Dubai", "lat": 25.2048, "lng": 55.2708},
    {"name": "Singapore", "lat": 1.3521, "lng": 103.8198},
]

incident_types = ["Theft", "Harassment", "Vandalism", "Assault"]
severities = ["Low", "Medium", "High", "Critical"]

def seed_data():
    count = 0
    print("Seeding global data...")
    for city in cities:
        print(f"Generating hotspots for {city['name']}...")
        # Percentage of "bad" areas
        for _ in range(15):
            # Random offset within ~2km
            lat_offset = random.uniform(-0.02, 0.02)
            lng_offset = random.uniform(-0.02, 0.02)
            
            IncidentHotspot.objects.create(
                lat=city["lat"] + lat_offset,
                lng=city["lng"] + lng_offset,
                type=random.choice(incident_types),
                severity=random.choice(severities),
                description=f"Automated report in {city['name']}"
            )
            count += 1
            
    print(f"Successfully added {count} global incident hotspots.")

if __name__ == "__main__":
    seed_data()
