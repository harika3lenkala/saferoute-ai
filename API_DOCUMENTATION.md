# SafeRoute AI - API Documentation

## Base URL
```
http://127.0.0.1:8000/api/
```

## Authentication
All endpoints (except login/register) require JWT authentication.

**Header:**
```
Authorization: Bearer <access_token>
```

---

## Endpoints

### 1. Authentication

#### POST `/api/token/`
**Description:** Login and obtain JWT tokens  
**Body:**
```json
{
  "username": "user@example.com",
  "password": "password123"
}
```
**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### POST `/api/token/refresh/`
**Description:** Refresh access token  
**Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

---

### 2. User Sync

#### GET `/api/user-sync/`
**Description:** Get user profile and emergency contacts  
**Auth:** Required  
**Response:**
```json
{
  "profile": {
    "full_name": "Jane Doe",
    "phone_number": "+1234567890",
    "gender": "Female",
    "reputation_score": 150,
    "last_updated": "2025-12-07T10:00:00Z"
  },
  "contacts": [
    {
      "id": 1,
      "name": "Emergency Contact",
      "phone_number": "+0987654321",
      "relationship": "Family",
      "preferred_method": "SMS"
    }
  ]
}
```

---

### 3. Data Sync (Offline Cache)

#### GET `/api/data-sync/?last_updated=2025-12-06T00:00:00Z`
**Description:** Get safety data (hotspots, safe zones, tips)  
**Auth:** Required  
**Query Params:**
- `last_updated` (optional): ISO 8601 timestamp for delta sync

**Response:**
```json
{
  "hotspots": [
    {
      "id": 1,
      "lat": 28.6139,
      "lng": 77.2090,
      "severity": "High",
      "type": "Harassment",
      "verified": true,
      "last_updated": "2025-12-07T09:00:00Z"
    }
  ],
  "safe_zones": [
    {
      "id": 1,
      "name": "City Police Station",
      "type": "Police Station",
      "lat": 28.6200,
      "lng": 77.2100
    }
  ],
  "safety_tips": [
    {
      "id": 1,
      "title": "Stay Alert at Night",
      "content": "Avoid isolated areas after dark.",
      "category": "General"
    }
  ]
}
```

---

### 4. Route Sync

#### GET `/api/route-sync/`
**Description:** Get cached safe routes  
**Auth:** Required  
**Response:**
```json
[
  {
    "id": 1,
    "name": "Route 1",
    "origin": "Location A",
    "destination": "Location B",
    "geometry": {"type": "LineString", "coordinates": [[77.2090, 28.6139]]},
    "base_distance": 2.5,
    "estimated_time": 15,
    "safety_score": {
      "score": 85,
      "label": "Very Safe"
    }
  }
]
```

---

### 5. Safe Route Suggestion

#### GET `/routes/suggest_routes/?origin=Location A&destination=Location B`
**Description:** Get safe route suggestions with ML scoring  
**Query Params:**
- `origin`: Starting location (address or place name)
- `destination`: Ending location

**Response:**
```json
{
  "routes": [
    {
      "id": 1,
      "name": "Route 1 (2.5 km)",
      "time": "15 mins",
      "distance": "2.5 km",
      "safety_score": 85,
      "safety_label": "Very Safe",
      "color": "green",
      "geometry": {"type": "LineString", "coordinates": []},
      "start_point": [28.6139, 77.2090],
      "end_point": [28.5562, 77.1000]
    }
  ]
}
```

---

## Offline Mode Behavior

- **Sync Trigger:** Only when battery > 20% AND network available
- **Report Queue:** Offline reports stored locally, synced when online
- **Map Tiles:** Cached using `flutter_map_tile_caching`
- **SOS Fallback:** SMS when no internet connection

---

## Error Responses

**400 Bad Request:**
```json
{
  "error": "Missing origin or destination"
}
```

**401 Unauthorized:**
```json
{
  "detail": "Authentication credentials were not provided."
}
```

**404 Not Found:**
```json
{
  "error": "Resource not found"
}
```
