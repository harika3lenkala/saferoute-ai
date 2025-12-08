import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
// import 'package:flutter_map_tile_caching/flutter_map_tile_caching.dart'; // Uncomment when dependency is active
import 'package:latlong2/latlong.dart';
import 'package:dio/dio.dart'; // For manual tile check if needed

class MapScreen extends StatefulWidget {
  const MapScreen({super.key});

  @override
  State<MapScreen> createState() => _MapScreenState();
}

class _MapScreenState extends State<MapScreen> {
  // TileLayer get _tileLayer {
  //   return TileLayer(
  //     urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
  //     userAgentPackageName: 'com.saferoute.ai',
  //     tileProvider: FMTC.instance('mapStore').getTileProvider(), // Hybrid Caching
  //   );
  // }
  // 
  // For now, using standard TileLayer. In real implementation with FMTC:
  // 1. Initialize FMTC in main.dart
  // 2. Use the provider above.

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('SafeRoute AI'),
        actions: [
          IconButton(
            icon: const Icon(Icons.download_for_offline),
            onPressed: () {
              _downloadRegion();
            },
          ),
        ],
      ),
      body: FlutterMap(
        options: MapOptions(
          initialCenter: const LatLng(51.5, -0.09), // Default to London for demo
          initialZoom: 13.0,
        ),
        children: [
          TileLayer(
            urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
            userAgentPackageName: 'com.saferoute.ai',
            // tileProvider: AssetTileProvider(assets: 'assets/map/offline.mbtiles'), // If MBTiles file exists
          ),
          PolylineLayer(
            polylines: [
              // Render cached routes here
            ],
          ),
        ],
      ),
    );
  }

  Future<void> _downloadRegion() async {
    // Mock download logic
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Downloading offline region...')),
    );
    // In real app: FMTC.instance('mapStore').download.startForeground(...)
  }
}
