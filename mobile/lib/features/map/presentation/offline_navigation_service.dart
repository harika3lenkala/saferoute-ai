import 'package:latlong2/latlong.dart';
import '../../core/database/db_helper.dart';
import 'dart:math';

class OfflineNavigationService {
  final DatabaseHelper dbHelper;

  OfflineNavigationService(this.dbHelper);

  Future<List<LatLng>> calculateRoute(LatLng start, LatLng end) async {
    // 1. Look for cached safe routes near the start/end points
    final cachedRoute = await _findNearestCachedRoute(start, end);
    if (cachedRoute != null) {
      print('Found cached safe route!');
      return cachedRoute;
    }

    // 2. Fallback: Generate straight line if no graph is available
    // Note: True offline routing requires a local graph file (OSM PBF/GraphHopper)
    // which is beyond the scope of this simplified demo.
    print('No cached route. Using direct path fallback (Beeline).');
    return [start, end];
  }

  Future<List<LatLng>?> _findNearestCachedRoute(LatLng start, LatLng end) async {
    final db = await dbHelper.database;
    final List<Map<String, dynamic>> routes = await db.query('routes');

    for (var route in routes) {
      // Decode points (simplified)
      // Implementation pending proper GeoJSON decoding of route['geometry']
    }
    return null;
  }

  double _calculateDistance(LatLng p1, LatLng p2) {
    var p = 0.017453292519943295;
    var c = cos;
    var a = 0.5 - c((p2.latitude - p1.latitude) * p) / 2 +
        c(p1.latitude * p) * c(p2.latitude * p) *
            (1 - c((p2.longitude - p1.longitude) * p)) / 2;
    return 12742 * asin(sqrt(a));
  }
}
