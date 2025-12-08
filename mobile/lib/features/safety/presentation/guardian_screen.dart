import 'package:flutter/material.dart';
import 'package:dio/dio.dart';

class GuardianScreen extends StatefulWidget {
  const GuardianScreen({super.key});

  @override
  State<GuardianScreen> createState() => _GuardianScreenState();
}

class _GuardianScreenState extends State<GuardianScreen> {
  final Dio dio = Dio();
  List<Map<String, dynamic>> guardians = [];
  bool isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadGuardians();
  }

  Future<void> _loadGuardians() async {
    try {
      final response = await dio.get('http://127.0.0.1:8000/communication/guardians/');
      setState(() {
        guardians = List<Map<String, dynamic>>.from(response.data);
        isLoading = false;
      });
    } catch (e) {
      print('Error loading guardians: $e');
      setState(() => isLoading = false);
    }
  }

  Future<void> _addGuardian() async {
    final nameController = TextEditingController();
    final phoneController = TextEditingController();
    final emailController = TextEditingController();

    await showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Add Guardian'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: nameController,
              decoration: const InputDecoration(labelText: 'Name'),
            ),
            TextField(
              controller: phoneController,
              decoration: const InputDecoration(labelText: 'Phone'),
            ),
            TextField(
              controller: emailController,
              decoration: const InputDecoration(labelText: 'Email (optional)'),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancel'),
          ),
          ElevatedButton(
            onPressed: () async {
              try {
                await dio.post(
                  'http://127.0.0.1:8000/communication/guardians/',
                  data: {
                    'name': nameController.text,
                    'phone': phoneController.text,
                    'email': emailController.text,
                  },
                );
                Navigator.pop(context);
                _loadGuardians();
              } catch (e) {
                print('Error adding guardian: $e');
              }
            },
            child: const Text('Add'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('My Guardians'),
        actions: [
          IconButton(
            icon: const Icon(Icons.add),
            onPressed: _addGuardian,
          ),
        ],
      ),
      body: isLoading
          ? const Center(child: CircularProgressIndicator())
          : guardians.isEmpty
              ? const Center(
                  child: Text(
                    'No guardians added yet.\nAdd trusted contacts to monitor your safety.',
                    textAlign: TextAlign.center,
                  ),
                )
              : ListView.builder(
                  itemCount: guardians.length,
                  itemBuilder: (context, index) {
                    final guardian = guardians[index];
                    return ListTile(
                      leading: CircleAvatar(
                        child: Text(guardian['name'][0].toUpperCase()),
                      ),
                      title: Text(guardian['name']),
                      subtitle: Text(guardian['phone']),
                      trailing: Chip(
                        label: Text(guardian['status']),
                        backgroundColor: guardian['status'] == 'accepted'
                            ? Colors.green
                            : Colors.orange,
                      ),
                    );
                  },
                ),
    );
  }
}
