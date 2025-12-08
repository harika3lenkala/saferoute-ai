import 'package:url_launcher/url_launcher.dart';

class SosService {
  Future<void> triggerSos() async {
    // 1. Try to send API request (if online)
    bool isOnline = false; // TODO: Check NetworkInfo
    
    if (isOnline) {
      // Send API call
    } else {
      // 2. Fallback to SMS
      await _sendSms();
    }
  }

  Future<void> _sendSms() async {
    final Uri smsLaunchUri = Uri(
      scheme: 'sms',
      path: '911', // Replace with emergency contact
      queryParameters: <String, String>{
        'body': 'HELP! I am in danger. My location is: [Last Known Lat/Lng]',
      },
    );
    
    if (await canLaunchUrl(smsLaunchUri)) {
      await launchUrl(smsLaunchUri);
    }
  }
}
