import requests

class WeatherService:
    @staticmethod
    def get_weather(lat, lng):
        """
        Fetch weather data from OpenMeteo API
        """
        try:
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lng}&current=temperature_2m,precipitation,weather_code&hourly=visibility"
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                current = data.get('current', {})
                
                # Interpret weather code (simplified)
                code = current.get('weather_code', 0)
                condition = "Clear"
                is_unsafe = False
                
                if code in [51, 53, 55, 61, 63, 65]: # Rain
                    condition = "Rainy"
                    is_unsafe = True
                elif code in [71, 73, 75]: # Snow
                    condition = "Snowy"
                    is_unsafe = True
                elif code >= 95: # Thunderstorm
                    condition = "Stormy"
                    is_unsafe = True
                
                return {
                    'temp': current.get('temperature_2m'),
                    'condition': condition,
                    'is_unsafe': is_unsafe,
                    'desc': f"{condition}, {current.get('temperature_2m')}°C"
                }
        except Exception as e:
            print(f"Weather API Error: {e}")
        
        return None
