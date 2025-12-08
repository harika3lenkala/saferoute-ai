import math
from datetime import datetime, timedelta
from django.utils import timezone
from .models import Trip, TripLocationUpdate

class TripTracker:
    def __init__(self, trip_id):
        self.trip = Trip.objects.get(id=trip_id)

    def update_location(self, lat, lng, speed=None):
        """
        Process a new location update and run safety checks
        """
        # Save location update
        TripLocationUpdate.objects.create(
            trip=self.trip,
            lat=lat,
            lng=lng
        )

        # Update trip's last known location
        self.trip.last_known_lat = lat
        self.trip.last_known_lng = lng
        self.trip.save()

        alerts = []

        # 1. Check Geofence (Route Deviation)
        if self.trip.geofence_enabled and self.trip.route:
            if self._is_off_route(lat, lng):
                self.trip.deviation_alerts_count += 1
                self.trip.save()
                alerts.append("Route Deviation Detected")
                
                # Auto-trigger SOS if deviation count exceeds threshold
                if self.trip.deviation_alerts_count >= 3:
                    self._trigger_auto_sos("Multiple route deviations detected")
                    alerts.append("AUTO-SOS TRIGGERED: Off-route")

        # 2. Check Speed / Stops
        if speed is not None:
            if speed < 1.0: # Less than 1 km/h considered stopped
                self.trip.stopped_duration += 1 # Assuming 1 min update interval
            else:
                self.trip.stopped_duration = 0
            
            if self.trip.stopped_duration > 10: # Stopped for > 10 mins
                alerts.append("Unusual Stop Detected")
                self._trigger_auto_sos("Unusual stop detected")
            
            self.trip.save()

        # 3. Check Check-in Status
        if self._is_check_in_overdue():
            alerts.append("Missed Check-in")
            self._trigger_auto_sos("Missed check-in")

        return alerts

    def _is_off_route(self, current_lat, current_lng):
        """
        Check if current location is too far from the planned route.
        Checks if the point is within X meters of any segment of the route.
        """
        if not self.trip.route or not self.trip.route.geometry:
            return False

        coordinates = self.trip.route.geometry.get('coordinates', [])
        if not coordinates:
            return False

        # Threshold in meters (e.g., 200m)
        THRESHOLD_METERS = 200
        min_dist = float('inf')

        # Find distance to nearest segment
        # Coordinates are usually [lng, lat] in GeoJSON
        for i in range(len(coordinates) - 1):
            p1 = coordinates[i] # [lng, lat]
            p2 = coordinates[i+1]
            
            # Simple check: distance to start or end of segment (optimization)
            # Full "distance to segment" logic is complex without GIS lib, 
            # so we'll check distance to points for now which is "safety enough" for high density paths
            # Improve: check every point
            
            d1 = self.calculate_distance(current_lat, current_lng, p1[1], p1[0])
            if d1 < min_dist: min_dist = d1
            
        # Also check last point
        last_p = coordinates[-1]
        d_last = self.calculate_distance(current_lat, current_lng, last_p[1], last_p[0])
        if d_last < min_dist: min_dist = d_last

        # If we are reasonably close to at least one point on the path
        # (This is a simplified "points" check, not full line string check)
        return min_dist > THRESHOLD_METERS 

    def _is_check_in_overdue(self):
        if not self.trip.last_check_in:
            # If never checked in, check against start time
            last_time = self.trip.start_time
        else:
            last_time = self.trip.last_check_in
        
        diff = timezone.now() - last_time
        return diff > timedelta(minutes=self.trip.check_in_interval + 5) # 5 min grace period

    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2):
        """
        Haversine formula to calculate distance in meters
        """
        R = 6371000 # Earth radius in meters
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = math.sin(delta_phi / 2.0) ** 2 + \
            math.cos(phi1) * math.cos(phi2) * \
            math.sin(delta_lambda / 2.0) ** 2
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c

    def _trigger_auto_sos(self, reason):
        """
        Automatically trigger SOS alert when dangerous situation detected
        """
        from core.notifications import send_emergency_alert
        
        # Mark trip as alert status
        self.trip.status = 'alert'
        self.trip.save()
        
        # Send notifications to emergency contacts
        try:
            send_emergency_alert(
                user=self.trip.user,
                trip=self.trip,
                alert_type='AUTO-SOS',
                reason=reason,
                location=(self.trip.last_known_lat, self.trip.last_known_lng)
            )
            print(f"Auto-SOS triggered for trip {self.trip.id}: {reason}")
        except Exception as e:
            print(f"Failed to send auto-SOS: {e}")
