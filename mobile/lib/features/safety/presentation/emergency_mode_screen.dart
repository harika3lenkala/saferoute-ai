import 'package:flutter/material.dart';
import '../data/sos_service.dart';

class EmergencyModeScreen extends StatelessWidget {
  final VoidCallback onExitEmergency;
  final SosService sosService = SosService();

  EmergencyModeScreen({super.key, required this.onExitEmergency});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      body: SafeArea(
        child: Column(
          children: [
            const Padding(
              padding: EdgeInsets.all(16.0),
              child: Text(
                'EMERGENCY MODE',
                style: TextStyle(
                  color: Colors.red,
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                  letterSpacing: 2.0,
                ),
              ),
            ),
            const Padding(
              padding: EdgeInsets.symmetric(horizontal: 16.0),
              child: Text(
                'Battery Critical. Minimal UI enabled.',
                style: TextStyle(color: Colors.white70),
              ),
            ),
            const Spacer(),
            
            // Big SOS Button
            Center(
              child: GestureDetector(
                onLongPress: () {
                  sosService.triggerSos();
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('SOS Triggered! SMS Sent.')),
                  );
                },
                child: Container(
                  width: 200,
                  height: 200,
                  decoration: BoxDecoration(
                    color: Colors.red,
                    shape: BoxShape.circle,
                    boxShadow: [
                      BoxShadow(
                        color: Colors.red.withOpacity(0.5),
                        blurRadius: 20,
                        spreadRadius: 10,
                      )
                    ],
                  ),
                  child: const Center(
                    child: Text(
                      'SOS',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 48,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                ),
              ),
            ),
            const Padding(
              padding: EdgeInsets.all(8.0),
              child: Text(
                'Long Press to Call Help',
                style: TextStyle(color: Colors.white54),
              ),
            ),
            const Spacer(),
            
            Padding(
              padding: EdgeInsets.all(16.0),
              child: ElevatedButton(
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.grey[800],
                  foregroundColor: Colors.white,
                ),
                onPressed: onExitEmergency,
                child: const Text('Exit Emergency Mode'),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
