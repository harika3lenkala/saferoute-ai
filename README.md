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
1.  **Clone/Navigate** to the project directory:
    ```bash
    cd saferoute_ai
    ```
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Database Setup**:
    ```bash
    python manage.py migrate
    ```
4.  **Create Superuser** (Optional, for Admin access):
    ```bash
    python manage.py createsuperuser
    ```
5.  **Run Server**:
    ```bash
    python manage.py runserver
    ```
6.  **Access App**: Open `http://127.0.0.1:8000/` in your browser.

## Future Integrations
-   **Real Routing API**: Replace the mock logic in `routes.views.suggest_routes` with calls to OSRM or Google Maps API.
-   **SMS/Email Service**: Integrate Twilio or SendGrid in `trips.views.sos_trigger` to send actual alerts.
-   **Live Location**: Use WebSockets (Django Channels) for real-time location updates instead of polling.
