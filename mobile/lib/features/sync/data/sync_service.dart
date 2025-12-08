import 'package:dio/dio.dart';
import 'package:battery_plus/battery_plus.dart';
import '../../core/network/network_info.dart';
import '../../core/database/db_helper.dart';

class SyncService {
  final Dio dio;
  final NetworkInfo networkInfo;
  final Battery battery;
  final DatabaseHelper dbHelper;
  
  // Replace with your actual backend URL (use 10.0.2.2 for Android Emulator)
  final String baseUrl = 'http://10.0.2.2:8000/api';

  SyncService({
    required this.dio,
    required this.networkInfo,
    required this.battery,
    required this.dbHelper,
  });

  Future<void> syncData() async {
    // 1. Check Network
    if (!await networkInfo.isConnected) {
      print('No internet connection. Skipping sync.');
      return;
    }

    // 2. Check Battery (> 20% required for heavy sync, > 40% preferred)
    final batteryLevel = await battery.batteryLevel;
    if (batteryLevel < 20) {
      print('Battery too low ($batteryLevel%). Skipping sync.');
      return;
    }

    try {
      print('Starting sync...');
      
      // 3. Push offline reports first
      await _syncOfflineReports();
      
      // 4. Sync Routes
      await _syncRoutes();
      
      // 5. Sync Safety Data (Hotspots)
      await _syncSafetyData();
      
      print('Sync completed successfully.');
    } catch (e) {
      print('Sync failed: $e');
    }
  }

  Future<void> _syncRoutes() async {
    final response = await dio.get('$baseUrl/route-sync/');
    if (response.statusCode == 200) {
      final List<dynamic> routes = response.data;
      for (var route in routes) {
        await dbHelper.insertRoute({
          'local_id': route['id'],
          'origin': route['origin'],
          'destination': route['destination'],
          'geometry': route['geometry'].toString(), // Simplified for demo
          'safety_score': route['safety_score']?['score'] ?? 0.0,
          'last_updated': route['last_updated'],
        });
      }
      print('Synced ${routes.length} routes.');
    }
  }

  Future<void> _syncSafetyData() async {
    // Determine last sync time for delta sync (TODO: store locally)
    final response = await dio.get('$baseUrl/data-sync/');
    
    if (response.statusCode == 200) {
      final List<dynamic> hotspots = response.data['hotspots'];
      final db = await dbHelper.database;
      
      final batch = db.batch();
      for (var hotspot in hotspots) {
        batch.insert(
          'hotspots', 
          {
            'id': hotspot['id'],
            'lat': hotspot['lat'],
            'lng': hotspot['lng'],
            'severity': hotspot['severity'],
            'type': hotspot['type'],
            'last_updated': hotspot['last_updated']
          },
          conflictAlgorithm: ConflictAlgorithm.replace
        );
      }
      await batch.commit();
      print('Synced ${hotspots.length} hotspots.');
    }
  }

  Future<void> _syncOfflineReports() async {
    final db = await dbHelper.database;
    final List<Map<String, dynamic>> reports = await db.query(
      'offline_reports',
      where: 'synced = ?',
      whereArgs: [0],
    );

    if (reports.isEmpty) {
      print('No offline reports to sync.');
      return;
    }

    for (var report in reports) {
      try {
        final response = await dio.post(
          'http://127.0.0.1:8000/safety/report/', // Adjust to your backend URL
          data: {
            'lat': report['lat'],
            'lng': report['lng'],
            'type': report['type'],
            'description': report['description'],
          },
        );

        if (response.statusCode == 200 || response.statusCode == 201) {
          // Mark as synced
          await db.update(
            'offline_reports',
            {'synced': 1},
            where: 'id = ?',
            whereArgs: [report['id']],
          );
          print('Synced offline report ${report['id']}');
        }
      } catch (e) {
        print('Failed to sync report ${report['id']}: $e');
      }
    }
  }
}
