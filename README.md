# SafeRoute AI - Intelligent Women Safety Route Prediction System

A hybrid offline-first safety navigation system with Django backend and Flutter mobile app.

## 🌟 Features

### Core Functionality
- **Safe Route Prediction**: ML-powered route scoring based on crime data, lighting, and foot traffic
- **One-Tap SOS**: Works online (API) and offline (SMS fallback)
- **Live Tracking**: Real-time location sharing with emergency contacts
- **Offline Navigation**: Cached maps and routes work without internet
- **Community Reporting**: Submit incident reports (queued offline, synced later)
- **Nearby Safe Places**: Police stations, hospitals, open shops
- **Low Battery Mode**: Reduced GPS usage when battery < 40%

### System Modes
- **Online Mode**: Real-time safety data, live alerts, route scoring, report sync
- **Offline Mode**: Cached maps + GPS, SMS SOS, silent tracking, queued reports

## 🛠️ Tech Stack

**Backend:**
- Django 4.2+ with Django REST Framework
- JWT Authentication (`djangorestframework-simplejwt`)
- SQLite (dev) / PostgreSQL (production)
- OSRM for routing
- Scikit-learn for ML safety scoring

**Mobile:**
- Flutter 3.2+
- SQLite (sqflite) for offline storage
- flutter_map + flutter_map_tile_caching for offline maps
- Battery-aware sync engine
- TFLite placeholder for on-device ML

## 📦 Installation

### Backend Setup

1. **Clone and navigate:**
   ```bash
   cd saferoute-ai
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install djangorestframework-simplejwt
   ```

4. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run server:**
   ```bash
   python manage.py runserver
   ```

### Mobile Setup

1. **Navigate to mobile directory:**
   ```bash
   cd mobile
   ```

2. **Install Flutter dependencies:**
   ```bash
   flutter pub get
   ```

3. **Update backend URL** in `lib/features/sync/data/sync_service.dart`:
   - For Android Emulator: `http://10.0.2.2:8000/api`
   - For iOS Simulator: `http://127.0.0.1:8000/api`
   - For Physical Device: `http://<YOUR_IP>:8000/api`

4. **Run app:**
   ```bash
   flutter run
   ```

## 🔑 API Endpoints

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for complete API reference.

**Key Endpoints:**
- `POST /api/token/` - Login (JWT)
- `GET /api/user-sync/` - User profile sync
- `GET /api/data-sync/` - Safety data (hotspots, safe zones)
- `GET /api/route-sync/` - Cached routes
- `GET /routes/suggest_routes/` - Safe route suggestion

## 🧪 Testing

### Offline Mode Testing

1. **Cache Data (Online):**
   - Open mobile app with internet
   - Navigate to map, trigger sync (pull-to-refresh)
   - Download region (tap download icon)

2. **Test Offline:**
   - Turn off WiFi/Data on device
   - Open app - map should load from cache
   - Enter start/destination - uses cached routes
   - Trigger SOS - should attempt SMS

3. **Test Sync:**
   - Create offline report (no internet)
   - Turn internet back on
   - Sync should upload queued reports

### Low Battery Mode Testing

1. **Simulate Low Battery:**
   - Android: Settings > Developer Options > Battery Level
   - Set to 15%

2. **Verify Behavior:**
   - App switches to Emergency Mode (black UI, red SOS button)
   - GPS accuracy reduced
   - Sync disabled

## 📁 Project Structure

```
saferoute-ai/
├── api/                    # REST API for mobile sync
│   ├── views.py           # UserSyncView, DataSyncView, RouteSyncView
│   ├── serializers.py     # DRF serializers
│   └── urls.py            # JWT + sync endpoints
├── accounts/              # User profiles, emergency contacts
├── routes/                # Route suggestion & ML scoring
├── safety/                # Incident reports, safe zones, hotspots
├── trips/                 # Live tracking
├── mobile/                # Flutter app
│   ├── lib/
│   │   ├── core/
│   │   │   ├── database/  # SQLite (routes, hotspots, offline_reports)
│   │   │   ├── network/   # Connectivity check
│   │   │   └── battery/   # Battery manager
│   │   └── features/
│   │       ├── auth/      # Login (future)
│   │       ├── map/       # Map, offline navigation
│   │       ├── safety/    # SOS, emergency mode
│   │       └── sync/      # Background sync service
│   └── pubspec.yaml
├── API_DOCUMENTATION.md   # API reference
├── README_HYBRID.md       # Hybrid system docs
└── architecture_diagram.mermaid
```

## 🔒 Security Notes

- JWT tokens expire after 1 day (configurable in `settings.py`)
- Emergency contacts stored encrypted (future: SQLCipher)
- SMS fallback uses device default SMS app
- Location data only shared with explicit consent

## 🚀 Deployment

### Backend (Production)
1. Switch to PostgreSQL in `settings.py`
2. Set `DEBUG = False`
3. Configure `ALLOWED_HOSTS`
4. Use gunicorn/uwsgi + nginx
5. Set up HTTPS

### Mobile (Production)
1. Build release APK: `flutter build apk --release`
2. Build iOS: `flutter build ios --release`
3. Update API base URL to production server

## 📚 Documentation

- [API Documentation](API_DOCUMENTATION.md)
- [Walkthrough](C:\Users\Lenovo\.gemini\antigravity\brain\62b1059f-3eb6-46e0-8b44-a04ccc9344fe\walkthrough.md)
- [Architecture Diagram](architecture_diagram.mermaid)

## 🤝 Contributing

This is a safety-focused project. Contributions welcome for:
- Improved ML models
- Better offline routing algorithms
- UI/UX enhancements
- Security improvements

## 📄 License

MIT License - See LICENSE file

## 🆘 Support

For issues or questions, please open a GitHub issue.

---

**Built with ❤️ for women's safety**
