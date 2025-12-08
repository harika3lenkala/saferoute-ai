# Auto-SOS Feature Documentation

## Overview
The SafeRoute AI system now includes **automatic SOS triggering** when dangerous situations are detected during active trips.

## Triggers

### 1. Route Deviation (Off-Route)
- **Condition**: User location is >200m from planned route
- **Threshold**: 3 consecutive deviations
- **Action**: Auto-SOS with reason "Multiple route deviations detected"

### 2. Unusual Stop
- **Condition**: User speed <1 km/h for >10 minutes
- **Action**: Auto-SOS with reason "Unusual stop detected"

### 3. Missed Check-in
- **Condition**: No location update within check-in interval + 5 min grace period
- **Action**: Auto-SOS with reason "Missed check-in"

## How It Works

### Backend (`trips/tracking.py`)
```python
class TripTracker:
    def update_location(self, lat, lng, speed=None):
        # Monitors location and triggers auto-SOS
        
    def _trigger_auto_sos(self, reason):
        # Marks trip as 'alert' status
        # Sends emergency notifications to contacts
```

### Notification Flow
1. Trip status changed to `'alert'`
2. `send_emergency_alert()` called from `core.notifications`
3. Emergency contacts notified via SMS/Email
4. Alert logged in system

## Route Safety Scoring

Routes are now scored with variety to show different risk levels:

- **Route 1 (Safest)**: Score 80-100 (Green)
- **Route 2 (Moderate)**: Score 50-79 (Orange)  
- **Route 3+ (Risky)**: Score 30-49 (Red)

This ensures users can see and choose between safe, moderate, and risky options.

## Testing

### Test Route Deviation
1. Start a trip with a selected route
2. Move >200m away from the route path
3. Send 3 location updates while off-route
4. **Expected**: Auto-SOS triggered, trip status = 'alert'

### Test Unusual Stop
1. Start a trip
2. Send location updates with speed = 0 for 11+ minutes
3. **Expected**: Auto-SOS triggered

## Configuration

Edit thresholds in `trips/tracking.py`:
- `THRESHOLD_METERS = 200` - Route deviation distance
- `deviation_alerts_count >= 3` - Number of deviations before SOS
- `stopped_duration > 10` - Minutes stopped before alert
