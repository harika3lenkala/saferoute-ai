import 'package:flutter/material.dart';
import 'dart:async';

class FakeCallScreen extends StatefulWidget {
  const FakeCallScreen({super.key});

  @override
  State<FakeCallScreen> createState() => _FakeCallScreenState();
}

class _FakeCallScreenState extends State<FakeCallScreen> {
  String callerName = "Mom";
  String callerNumber = "+1234567890";
  int delaySeconds = 5;
  bool isCallActive = false;

  void _triggerFakeCall() {
    setState(() => isCallActive = true);
    
    Future.delayed(Duration(seconds: delaySeconds), () {
      _showIncomingCall();
    });
  }

  void _showIncomingCall() {
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (context) => Dialog(
        backgroundColor: Colors.black87,
        child: Container(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const CircleAvatar(
                radius: 50,
                child: Icon(Icons.person, size: 50),
              ),
              const SizedBox(height: 20),
              Text(
                callerName,
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                ),
              ),
              Text(
                callerNumber,
                style: const TextStyle(color: Colors.white70),
              ),
              const SizedBox(height: 40),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                children: [
                  // Decline button
                  FloatingActionButton(
                    backgroundColor: Colors.red,
                    onPressed: () {
                      Navigator.pop(context);
                      setState(() => isCallActive = false);
                    },
                    child: const Icon(Icons.call_end),
                  ),
                  // Accept button
                  FloatingActionButton(
                    backgroundColor: Colors.green,
                    onPressed: () {
                      Navigator.pop(context);
                      setState(() => isCallActive = false);
                      _showCallScreen();
                    },
                    child: const Icon(Icons.call),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  void _showCallScreen() {
    showDialog(
      context: context,
      builder: (context) => Dialog(
        backgroundColor: Colors.black87,
        child: Container(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const CircleAvatar(
                radius: 50,
                child: Icon(Icons.person, size: 50),
              ),
              const SizedBox(height: 20),
              Text(
                callerName,
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 10),
              const Text(
                'Connected',
                style: TextStyle(color: Colors.green),
              ),
              const SizedBox(height: 40),
              FloatingActionButton(
                backgroundColor: Colors.red,
                onPressed: () => Navigator.pop(context),
                child: const Icon(Icons.call_end),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Fake Call'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Configure Fake Call',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 20),
            TextField(
              decoration: const InputDecoration(labelText: 'Caller Name'),
              controller: TextEditingController(text: callerName),
              onChanged: (value) => callerName = value,
            ),
            TextField(
              decoration: const InputDecoration(labelText: 'Caller Number'),
              controller: TextEditingController(text: callerNumber),
              onChanged: (value) => callerNumber = value,
            ),
            const SizedBox(height: 20),
            Text('Delay: $delaySeconds seconds'),
            Slider(
              value: delaySeconds.toDouble(),
              min: 0,
              max: 30,
              divisions: 30,
              onChanged: (value) {
                setState(() => delaySeconds = value.toInt());
              },
            ),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.all(16),
                  backgroundColor: Colors.deepPurple,
                ),
                onPressed: isCallActive ? null : _triggerFakeCall,
                child: Text(
                  isCallActive
                      ? 'Call incoming in $delaySeconds sec...'
                      : 'Trigger Fake Call',
                  style: const TextStyle(fontSize: 18),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
