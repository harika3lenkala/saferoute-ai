console.log("Dashboard JS Loaded");

// Initialize map
var map = L.map('map').setView([17.3850, 78.4867], 12);

// Tile Layer
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap Contributors'
}).addTo(map);

let userMarker;
let routeLayer;

// Get user's real location
function getUserLocation() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(showPosition, showError);
    } else {
        alert("Geolocation is not supported by your browser");
    }
}

function showPosition(position) {
    const lat = position.coords.latitude;
    const lon = position.coords.longitude;

    console.log("User location:", lat, lon);

    if (userMarker) map.removeLayer(userMarker);

    userMarker = L.marker([lat, lon]).addTo(map)
        .bindPopup("📍 Your Location")
        .openPopup();

    map.setView([lat, lon], 14);
}

function showError(error) {
    alert("Unable to retrieve location. Enable GPS.");
}

function findSafeRoute() {
    fetch('/core/api/safe_route/')  // <-- URL must match your API
    .then(response => response.json())
    .then(data => {
        if (!data.route || data.route.length === 0) {
            alert("No route available in database.");
            return;
        }

        const routePoints = data.route.map(p => [p.lat, p.lng]);

        if (routeLayer) map.removeLayer(routeLayer);

        routeLayer = L.polyline(routePoints, { color: 'blue' }).addTo(map);
        map.fitBounds(routeLayer.getBounds());
    })
    .catch(err => alert("Error fetching safe route: " + err));
}

// Attach function to button
document.getElementById("findRouteBtn").addEventListener("click", () => {
    const selectedRoute = document.getElementById("routeSelect").value;
    getUserLocation();
    setTimeout(() => {
        findSafeRoute(selectedRoute);
    }, 2000);
});

function findSafeRoute(routeName="") {
    let url = '/core/api/safe_route/';
    if (routeName) {
        url += '?name=' + encodeURIComponent(routeName);
    }

    fetch(url)
    .then(response => response.json())
    .then(data => {
        if (!data.route || data.route.length === 0) {
            alert("No route available in database.");
            return;
        }

        const routePoints = data.route.map(p => [p.lat, p.lng]);

        if (routeLayer) map.removeLayer(routeLayer);

        routeLayer = L.polyline(routePoints, { color: 'blue' }).addTo(map);
        map.fitBounds(routeLayer.getBounds());
    })
    .catch(err => alert("Error fetching safe route: " + err));
}
