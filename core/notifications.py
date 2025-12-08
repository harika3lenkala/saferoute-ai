from django.core.mail import send_mail
from django.conf import settings
from trips.models import Trip

class NotificationService:
    @staticmethod
    def send_alert(trip, alert_type, message=None):
        """
        Send alert to emergency contacts
        """
        contacts = trip.user.emergency_contacts.all()
        if not contacts:
            print(f"No emergency contacts for user {trip.user.username}")
            return

        subject = f"🚨 SAFETY ALERT: {trip.user.first_name} needs help!"
        
        if alert_type == 'SOS':
            body = f"SOS Triggered! {trip.user.first_name} has pressed the panic button.\n"
        elif alert_type == 'START':
            subject = f"Trip Started: {trip.user.first_name} is on the way."
            body = f"{trip.user.first_name} has started a trip from {trip.origin} to {trip.destination}.\n"
        elif alert_type == 'DEVIATION':
            body = f"Route Deviation Detected. {trip.user.first_name} is off the planned route.\n"
        elif alert_type == 'STOP':
            body = f"Unusual Stop Detected. {trip.user.first_name} has been stopped for too long.\n"
        else:
            body = f"Safety Alert: {message}\n"

        body += f"\nTrack live location here: {settings.SITE_URL}/trips/track/{trip.shared_link_slug}/"
        
        # Mock sending SMS/Email
        print(f"--- SENDING NOTIFICATION ({alert_type}) ---")
        print(f"To: {[c.phone_number for c in contacts]}")
        print(f"Subject: {subject}")
        print(f"Body: {body}")
        print("----------------------------------------")

        # In production:
        # send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [c.email for c in contacts])
        # send_sms(...)
