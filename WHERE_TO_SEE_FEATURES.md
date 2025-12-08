# Where to See New Features

## 🌐 Web Interface (Django)

### Current Features (Already Visible):
1. **Home Page** (`http://127.0.0.1:8000/`)
   - Dashboard with trip overview
   - SOS button
   - Start Trip button

2. **Safe Route Finder** (`http://127.0.0.1:8000/routes/start-trip/`)
   - Enter origin/destination
   - Now shows **3 routes**: Safe (green), Moderate (orange), Risky (red)
   - Try demo locations: "India Gate", "Connaught Place", "Red Fort"

3. **Live Tracking** (`http://127.0.0.1:8000/trips/`)
   - View active trips
   - **Auto-SOS** triggers when off-route 3+ times

### New API Endpoints (Backend Only - No UI Yet):
These work via API calls:

**Guardian Network:**
- `GET/POST http://127.0.0.1:8000/communication/guardians/`

**Follow Me:**
- `POST http://127.0.0.1:8000/communication/follow-me/`

**Fake Call Settings:**
- `GET/POST http://127.0.0.1:8000/communication/fake-call/`

**Alarm:**
- `POST http://127.0.0.1:8000/communication/alarm/`

---

## 📱 Mobile App (Flutter)

### To See Mobile Features:

1. **Navigate to mobile directory:**
   ```bash
   cd mobile
   ```

2. **Run the app:**
   ```bash
   flutter run
   ```

3. **Available Screens:**
   - **Map Screen** (default) - Offline maps
   - **Guardian Screen** - Add/manage guardians
   - **Fake Call Screen** - Configure fake calls
   - **Emergency Mode** - Activates at <20% battery

---

## 🧪 Testing New Features

### Test Route Variety (Safe/Moderate/Risky):
1. Go to: `http://127.0.0.1:8000/routes/start-trip/`
2. Enter:
   - **Origin:** India Gate
   - **Destination:** Connaught Place
3. Click "Find Safe Routes"
4. **You should see 3 routes with different colors:**
   - Route 1: Green (Very Safe, score 80-100)
   - Route 2: Orange (Moderate, score 50-79)
   - Route 3: Red (Risky, score 30-49)

### Test Auto-SOS (Backend):
The auto-SOS feature works during active trips when:
- User goes off-route 3+ times
- User stops for >10 minutes
- Check-in is missed

**To see it in action:**
1. Start a trip
2. The system monitors location updates
3. Alerts appear in terminal/logs when triggered

### Test Guardian Network (API):
```bash
# Add a guardian
curl -X POST http://127.0.0.1:8000/communication/guardians/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Mom",
    "phone": "+1234567890",
    "email": "mom@example.com"
  }'

# View guardians
curl http://127.0.0.1:8000/communication/guardians/
```

---

## 🎨 Want to Add Web UI for New Features?

I can create web pages for:
- Guardian management page
- Follow Me timer page
- Alarm activation button

**Would you like me to create these web interfaces?**

---

## 📊 Summary

**What's Changed:**
1. ✅ Routes now show variety (safe/moderate/risky)
2. ✅ Auto-SOS on route deviation
3. ✅ Guardian Network (API ready)
4. ✅ Follow Me tracking (API ready)
5. ✅ Fake Call (Mobile app ready)
6. ✅ Alarm (API ready)

**What You Can See Now:**
- Web: Route variety on `/routes/start-trip/`
- Mobile: All features (run `flutter run` in mobile directory)
- API: Test endpoints with curl/Postman
