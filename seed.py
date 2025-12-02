import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saferoute_ai.settings')
django.setup()

from safety.models import IncidentHotspot, SafeZone, SafetyTip

def seed():
    print("Seeding data...")

    # Safety Tips
    tips = [
        {"title": "Share your live location", "content": "Always share your live location with trusted contacts when traveling alone.", "category": "General", "priority": 10},
        {"title": "Stay in well-lit areas", "content": "Avoid dark alleys and stick to main roads with streetlights.", "category": "Route", "priority": 8},
        {"title": "Trust your instincts", "content": "If a situation feels unsafe, leave immediately and head to a public place.", "category": "General", "priority": 9},
        {"title": "Keep emergency numbers handy", "content": "Save local police and emergency numbers on speed dial.", "category": "Preparation", "priority": 7},
    ]
    
    for t in tips:
        SafetyTip.objects.get_or_create(title=t['title'], defaults=t)
    print(f"Seeded {len(tips)} Safety Tips.")

    # Safe Zones (Mock data for Delhi)
    zones = [
        {"name": "Connaught Place Police Station", "type": "Police Station", "lat": 28.6315, "lng": 77.2167, "description": "Central police station."},
        {"name": "RML Hospital", "type": "Hospital", "lat": 28.6256, "lng": 77.1996, "description": "Government hospital with 24/7 emergency."},
        {"name": "Central Park", "type": "Public Area", "lat": 28.6328, "lng": 77.2197, "description": "Crowded public park with security."},
    ]

    for z in zones:
        SafeZone.objects.get_or_create(name=z['name'], defaults=z)
    print(f"Seeded {len(zones)} Safe Zones.")

    # Hotspots (Mock data)
    hotspots = [
        {"lat": 28.6400, "lng": 77.2200, "severity": "High", "type": "Theft", "description": "Frequent snatching incidents reported."},
        {"lat": 28.6100, "lng": 77.2300, "severity": "Medium", "type": "Harassment", "description": "Poorly lit area."},
    ]

    for h in hotspots:
        IncidentHotspot.objects.get_or_create(lat=h['lat'], lng=h['lng'], defaults=h)
    print(f"Seeded {len(hotspots)} Incident Hotspots.")

    print("Seeding complete.")

if __name__ == '__main__':
    seed()
