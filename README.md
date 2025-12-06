# SafeRoute AI - Project Walkthrough

## Overview
SafeRoute AI is a Django-based web application designed to enhance women's safety during travel. It provides intelligent route predictions based on safety scores, live trip sharing, and SOS features.

## Features Implemented
1.  **Authentication & Profiles**:
    -   User registration and login.
    -   Profile management with emergency contacts.
2.  **Route Safety Prediction**:
    -   Mocked route suggestion API (`/routes/api/suggest/`).
    -   Safety scoring based on route type (Main Road vs. Back Alley).
    -   Visual map interface using Leaflet.js.
3.  **Trip Management**:
    -   Start a trip with a selected route.
    -   Live tracking dashboard.
    -   Public tracking link for sharing with friends/family.
4.  **Safety Features**:
    -   **Global SOS Button**: Always visible for logged-in users.
    -   **Incident Reporting**: Users can report unsafe areas.
    -   **Safety Tips**: Curated list of safety advice.
5.  **Offline Capabilities (PWA)**:
    -   `manifest.json` and `sw.js` for basic offline caching.

## How to Run Locally

### Step-by-Step Instructions

1.  **Navigate** to the project directory:
    ```bash
    cd c:\Users\Lenovo\saferoute-ai
    ```

2.  **Create and Activate Virtual Environment** (if not already done):
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```
3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    
    **Important**: Make sure you have activated the virtual environment before running this command. The `requirements.txt` includes:
    - Django 4.2
    - djangorestframework
    - django-environ (for .env file support)
    - Pillow (for image handling)
4.  **Configure Environment Variables**:
    - A `.env` file already exists in the project root with default settings
    - For reference, see `.env.example` for all available options
    - **Never commit `.env` to version control** (it's in `.gitignore`)

5.  **Database Setup**:
    ```bash
    python manage.py migrate
    ```
6.  **Seed Sample Data** (Optional but recommended):
    ```bash
    python seed.py
    ```
    This will populate the database with sample safety tips, safe zones, and incident hotspots.

7.  **Create Superuser** (Optional, for Admin access):
    ```bash
    python manage.py createsuperuser
    ```

8.  **Run Server**:
    ```bash
    python manage.py runserver
    ```

9.  **Access App**: Open `http://127.0.0.1:8000/` in your browser.

### Troubleshooting

**Error: `ModuleNotFoundError: No module named 'environ'`**

This means `django-environ` is not installed in your virtual environment. Fix it by:

1. Make sure your virtual environment is activated (you should see `(venv)` in your terminal)
2. Run: `pip install django-environ`
3. Verify installation: `pip list | findstr django-environ`

**Error: Database issues**

If you encounter database errors, try:
```bash
del db.sqlite3
python manage.py migrate
python seed.py
```

## Future Integrations
-   **Real Routing API**: Replace the mock logic in `routes.views.suggest_routes` with calls to OSRM or Google Maps API.
-   **SMS/Email Service**: Integrate Twilio or SendGrid in `trips.views.sos_trigger` to send actual alerts.
-   **Live Location**: Use WebSockets (Django Channels) for real-time location updates instead of polling.
