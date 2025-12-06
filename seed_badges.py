import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saferoute_ai.settings')
django.setup()

from gamification.models import Badge

badges = [
    {
        'name': 'Safety First',
        'description': 'Completed your first safe trip',
        'icon': '🛡️',
        'points_required': 0
    },
    {
        'name': 'Night Rider',
        'description': 'Completed 5 trips at night safely',
        'icon': '🌙',
        'points_required': 100
    },
    {
        'name': 'Community Guardian',
        'description': 'Reported 5 incidents to help others',
        'icon': '🦸',
        'points_required': 200
    },
    {
        'name': 'Marathoner',
        'description': 'Traveled over 100km safely',
        'icon': '🏃',
        'points_required': 500
    }
]

for b in badges:
    Badge.objects.get_or_create(name=b['name'], defaults=b)
    print(f"Created badge: {b['name']}")

print("Seeding complete!")
