# Test Geocoding
# Run this in Django shell: python manage.py shell

from routes.views import geocode

# Test demo locations
print("Testing demo locations:")
print("Delhi:", geocode("Delhi"))
print("Mumbai:", geocode("Mumbai"))
print("CP:", geocode("CP"))
print("India Gate:", geocode("India Gate"))

# Test API call
print("\nTesting API geocoding:")
print("New York:", geocode("New York"))
print("London:", geocode("London"))
