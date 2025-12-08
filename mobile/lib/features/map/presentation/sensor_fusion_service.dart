import 'package:geolocator/geolocator.dart';
import '../../core/battery/battery_manager.dart';
import '../../core/network/network_info.dart';

class SensorFusionLocationService {
  final BatteryManager batteryManager;
  final NetworkInfo networkInfo;

  SensorFusionLocationService({
    required this.batteryManager,
    required this.networkInfo,
  });

  Future<Position> getCurrentPosition() async {
    LocationAccuracy accuracy = LocationAccuracy.high;
    
    // Adaptive Accuracy based on Battery & Network
    if (batteryManager.currentMode == AppMode.emergency) {
      // Lowest power consumption
      accuracy = LocationAccuracy.lowest;
    } else if (batteryManager.currentMode == AppMode.lowBattery) {
      accuracy = LocationAccuracy.medium;
    }

    // If no network, GPS is the only reliable source, but expensive
    // We might want to throttle updates in a real implementation
    
    return await Geolocator.getCurrentPosition(desiredAccuracy: accuracy);
  }

  Stream<Position> getPositionStream() {
    LocationSettings locationSettings;

    if (batteryManager.currentMode == AppMode.emergency) {
      locationSettings = const LocationSettings(
        accuracy: LocationAccuracy.lowest,
        distanceFilter: 50, // Only notify if moved 50m
      );
    } else {
      locationSettings = const LocationSettings(
        accuracy: LocationAccuracy.high,
        distanceFilter: 10,
      );
    }

    return Geolocator.getPositionStream(locationSettings: locationSettings);
  }
}
