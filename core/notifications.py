from django.core.mail import send_mail
from django.conf import settings
from trips.models import Trip
from .sms_service import SMSService

class NotificationService:
    @staticmethod
    def send_alert(trip, alert_type, message=None, lat=None, lng=None):
        """
        Send alert to emergency contacts with location information
        """
        contacts = trip.user.emergency_contacts.all()
        if not contacts:
            print(f"No emergency contacts for user {trip.user.username}")
            return

        user_name = trip.user.first_name or trip.user.username
        subject = f"🚨 SAFETY ALERT: {user_name} needs help!"
        
        if alert_type == 'SOS':
            body = f"🚨 EMERGENCY SOS ALERT! 🚨\n\n"
            body += f"{user_name} has pressed the panic button and needs IMMEDIATE HELP!\n\n"
            
            # Add location information if available
            if lat and lng:
                body += f"📍 CURRENT LOCATION:\n"
                body += f"   Latitude: {lat}\n"
                body += f"   Longitude: {lng}\n\n"
                body += f"🗺️ VIEW ON MAP:\n"
                body += f"   https://maps.google.com/?q={lat},{lng}\n\n"
            elif trip.last_known_lat and trip.last_known_lng:
                body += f"📍 LAST KNOWN LOCATION:\n"
                body += f"   Latitude: {trip.last_known_lat}\n"
                body += f"   Longitude: {trip.last_known_lng}\n\n"
                body += f"🗺️ VIEW ON MAP:\n"
                body += f"   https://maps.google.com/?q={trip.last_known_lat},{trip.last_known_lng}\n\n"
            
            body += f"⚠️ PLEASE TAKE IMMEDIATE ACTION:\n"
            body += f"   1. Call {user_name} immediately\n"
            body += f"   2. Contact local authorities if needed\n"
            body += f"   3. Track live location using link below\n\n"
            
        elif alert_type == 'START':
            if trip.origin == "Follow Me Session":
                 subject = f"Follow Me: {user_name} is sharing their location."
                 body = f"{user_name} has started a 'Follow Me' session. They will check in every {trip.check_in_interval} minutes.\n"
                 body += f"If they fail to check in, you will be automatically alerted.\n"
            else:
                subject = f"Trip Started: {user_name} is on the way."
                body = f"{user_name} has started a trip from {trip.origin} to {trip.destination}.\n"
        elif alert_type == 'DEVIATION':
            body = f"Route Deviation Detected. {user_name} is off the planned route.\n"
        elif alert_type == 'SHARE':
            subject = f"Live Location Shared: {user_name}"
            body = f"{user_name} is sharing their live location with you manually.\n"
        elif alert_type == 'ALARM':
            subject = f"🚨 ALARM ACTIVATED: {user_name} needs help!"
            body = f"{user_name} has activated the EMERGENCY ALARM.\n"
            body += f"They might be in danger. Please contact them immediately.\n"
        elif alert_type == 'STOP':
            body = f"Unusual Stop Detected. {user_name} has been stopped for too long.\n"
        else:
            body = f"Safety Alert: {message}\n"

        body += f"\n🔗 TRACK LIVE LOCATION:\n   {settings.SITE_URL}/trips/track/{trip.shared_link_slug}/\n"
        body += f"\n⏰ Alert sent at: {trip.start_time.strftime('%I:%M %p, %d %b %Y')}"
        
        # Display notification details
        print(f"\n{'='*60}")
        print(f"📱 SENDING EMERGENCY NOTIFICATION ({alert_type})")
        print(f"{'='*60}")
        print(f"👤 User: {user_name}")
        print(f"📞 Emergency Contacts: {', '.join([c.name for c in contacts])}")
        print(f"📧 Phone Numbers: {', '.join([c.phone_number for c in contacts])}")
        print(f"\n📨 MESSAGE CONTENT:")
        print(f"{'-'*60}")
        print(f"Subject: {subject}")
        print(f"{'-'*60}")
        print(body)
        print(f"{'='*60}\n")

        # Actually send notifications via Twilio
        for contact in contacts:
            if contact.preferred_method == 'SMS' or contact.preferred_method == 'Call':
                # Send SMS
                sms_result = SMSService.send_sms(contact.phone_number, body)
                
                if sms_result['success']:
                    print(f"✅ SMS delivered to {contact.name} ({contact.phone_number})")
                else:
                    print(f"⚠️ SMS failed to {contact.name}: {sms_result['error']}")
                    # Fallback to Email if SMS fails (critical for SOS)
                    # Fallback to Email if SMS fails (critical for SOS)
                    recipient_email = getattr(contact, 'email', None)
                    if not recipient_email and '@' in contact.phone_number:
                        recipient_email = contact.phone_number
                        
                    if recipient_email:
                        try:
                            print(f"📧 Fallback: Sending email to {recipient_email}")
                            send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [recipient_email])
                            print(f"✅ Fallback Email sent to {contact.name}")
                        except Exception as e:
                            print(f"⚠️ Fallback Email failed: {str(e)}")
                    else:
                        print(f"ℹ️ No email address available for fallback.")

                # Make call if preferred method is Call
                if contact.preferred_method == 'Call':
                    call_message = f"Emergency alert for {user_name}. They have triggered an SOS alert and need immediate help. Please check your SMS for location details."
                    call_result = SMSService.make_call(contact.phone_number, call_message)
                    
                    if call_result['success']:
                        print(f"✅ Call initiated to {contact.name} ({contact.phone_number})")
                    else:
                        print(f"⚠️ Call failed to {contact.name}: {call_result['error']}")
            
            # If explicit Email pref OR Fallback needed (and email exists)
            # We don't have email in EmergencyContact model usually? Let's assume we can't fallback unless we added an email field.
            # I'll check the EmergencyContact model first.
            
            elif contact.preferred_method == 'Email':
                # Send email (if configured)
                try:
                    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [contact.phone_number])
                    print(f"✅ Email sent to {contact.name}")
                except Exception as e:
                    print(f"⚠️ Email failed to {contact.name}: {str(e)}")

