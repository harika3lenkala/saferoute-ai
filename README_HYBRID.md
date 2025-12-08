# SafeRoute AI - Hybrid System

This project transforms SafeRoute AI into an offline-first hybrid system with a Django backend and Flutter mobile application.

## 🚀 Features
- **Offline Navigation**: Navigate without internet using cached data and local route generation.
- **Emergency Mode**: Low-battery optimized UI with critical functions only.
- **SOS with SMS Fallback**: Triggers SMS when internet is unavailable.
- **Background Sync**: Smart data synchronization based on battery and network status.
- **On-Device Safety ML**: (Scaffold) Runs safety prediction models locally.

## 📂 Project Structure
- `saferoute_ai/`: Django Backend
  - `api/`: REST API for mobile sync
  - `core/`: Main web app logic
- `mobile/`: Flutter Mobile App
  - `lib/core/`: Infrastructure (Database, Network, Battery)
  - `lib/features/`: Feature modules (Map, Auth, Safety, Sync)

## 🛠️ Setup Instructions

### Backend (Django)
1. Navigate to root directory.
2. Install requirements (assuming virtual env is active):
   ```bash
   pip install -r requirements.txt
   ```
3. Run migrations:
   ```bash
   python manage.py migrate
   ```
4. Run server:
   ```bash
   python manage.py runserver
   ```

### Mobile App (Flutter)
1. Navigate to `mobile/`.
2. Get dependencies:
   ```bash
   flutter pub get
   ```
3. Run on device/emulator:
   ```bash
   flutter run
   ```

## 📱 Offline & Emergency Testing
- **Emergency Mode**: Manually trigger battery level < 20% in emulator settings to see the UI change.
- **Offline Maps**: Turn off WiFi/Data. Map should load from cache (if previously viewed).
- **SOS**: In offline mode, pressing SOS attempts to launch SMS app.
