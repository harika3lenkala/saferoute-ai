import 'package:battery_plus/battery_plus.dart';
import 'package:flutter/foundation.dart';

enum AppMode { normal, lowBattery, emergency }

class BatteryManager extends ChangeNotifier {
  final Battery _battery = Battery();
  AppMode _currentMode = AppMode.normal;
  int _batteryLevel = 100;

  BatteryManager() {
    _init();
  }

  AppMode get currentMode => _currentMode;
  int get batteryLevel => _batteryLevel;

  void _init() {
    _battery.onBatteryStateChanged.listen((state) {
      _checkBatteryLevel();
    });
    _checkBatteryLevel();
  }

  Future<void> _checkBatteryLevel() async {
    _batteryLevel = await _battery.batteryLevel;
    
    if (_batteryLevel < 20) {
      _setMode(AppMode.emergency);
    } else if (_batteryLevel < 40) {
      _setMode(AppMode.lowBattery);
    } else {
      _setMode(AppMode.normal);
    }
  }

  void _setMode(AppMode newMode) {
    if (_currentMode != newMode) {
      _currentMode = newMode;
      notifyListeners();
    }
  }
}
