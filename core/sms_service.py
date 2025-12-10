"""
SMS Service using Twilio
Sends emergency notifications via SMS and voice calls
"""
from django.conf import settings
import os

# Twilio will be imported only if credentials are configured
TWILIO_ENABLED = False
try:
    from twilio.rest import Client
    
    ACCOUNT_SID = getattr(settings, 'TWILIO_ACCOUNT_SID', os.getenv('TWILIO_ACCOUNT_SID'))
    AUTH_TOKEN = getattr(settings, 'TWILIO_AUTH_TOKEN', os.getenv('TWILIO_AUTH_TOKEN'))
    TWILIO_PHONE = getattr(settings, 'TWILIO_PHONE_NUMBER', os.getenv('TWILIO_PHONE_NUMBER'))
    
    if ACCOUNT_SID and AUTH_TOKEN and TWILIO_PHONE:
        twilio_client = Client(ACCOUNT_SID, AUTH_TOKEN)
        TWILIO_ENABLED = True
        print("✅ Twilio SMS Service: ENABLED")
    else:
        print("⚠️ Twilio SMS Service: DISABLED (credentials not configured)")
except ImportError:
    print("⚠️ Twilio SMS Service: DISABLED (twilio package not installed)")
    print("   Run: pip install twilio")


class SMSService:
    """Service for sending SMS and making voice calls"""
    
    @staticmethod
    def send_sms(to_number, message):
        """
        Send SMS to a phone number
        
        Args:
            to_number: Phone number in E.164 format (e.g., +1234567890)
            message: Message text to send
            
        Returns:
            dict: {'success': bool, 'message_sid': str or None, 'error': str or None}
        """
        if not TWILIO_ENABLED:
            print(f"📱 [SIMULATED SMS] To: {to_number}")
            print(f"   Message: {message[:100]}...")
            return {
                'success': False,
                'message_sid': None,
                'error': 'Twilio not configured. Check .env file for credentials.'
            }
        
        try:
            # Ensure phone number has + prefix
            if not to_number.startswith('+'):
                to_number = '+' + to_number.lstrip('0')
            
            message_obj = twilio_client.messages.create(
                body=message,
                from_=TWILIO_PHONE,
                to=to_number
            )
            
            print(f"✅ SMS SENT to {to_number}")
            print(f"   Message SID: {message_obj.sid}")
            
            return {
                'success': True,
                'message_sid': message_obj.sid,
                'error': None
            }
            
        except Exception as e:
            print(f"❌ SMS FAILED to {to_number}: {str(e)}")
            return {
                'success': False,
                'message_sid': None,
                'error': str(e)
            }
    
    @staticmethod
    def make_call(to_number, message_text):
        """
        Make an automated voice call
        
        Args:
            to_number: Phone number in E.164 format
            message_text: Text to be spoken (will be converted to speech)
            
        Returns:
            dict: {'success': bool, 'call_sid': str or None, 'error': str or None}
        """
        if not TWILIO_ENABLED:
            print(f"📞 [SIMULATED CALL] To: {to_number}")
            print(f"   Message: {message_text[:100]}...")
            return {
                'success': False,
                'call_sid': None,
                'error': 'Twilio not configured'
            }
        
        try:
            # Ensure phone number has + prefix
            if not to_number.startswith('+'):
                to_number = '+' + to_number.lstrip('0')
            
            # Create TwiML for text-to-speech
            twiml = f'<Response><Say voice="alice">{message_text}</Say></Response>'
            
            call = twilio_client.calls.create(
                twiml=twiml,
                from_=TWILIO_PHONE,
                to=to_number
            )
            
            print(f"✅ CALL INITIATED to {to_number}")
            print(f"   Call SID: {call.sid}")
            
            return {
                'success': True,
                'call_sid': call.sid,
                'error': None
            }
            
        except Exception as e:
            print(f"❌ CALL FAILED to {to_number}: {str(e)}")
            return {
                'success': False,
                'call_sid': None,
                'error': str(e)
            }
    
    @staticmethod
    def send_bulk_sms(phone_numbers, message):
        """
        Send SMS to multiple numbers
        
        Args:
            phone_numbers: List of phone numbers
            message: Message text
            
        Returns:
            dict: {'sent': int, 'failed': int, 'results': list}
        """
        results = []
        sent_count = 0
        failed_count = 0
        
        for number in phone_numbers:
            result = SMSService.send_sms(number, message)
            results.append({
                'number': number,
                'result': result
            })
            
            if result['success']:
                sent_count += 1
            else:
                failed_count += 1
        
        return {
            'sent': sent_count,
            'failed': failed_count,
            'results': results
        }
