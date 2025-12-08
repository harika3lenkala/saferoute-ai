import 'package:sqflite/sqflite.dart';
import 'package:path/path.dart';

class DatabaseHelper {
  static final DatabaseHelper _instance = DatabaseHelper._internal();
  factory DatabaseHelper() => _instance;
  static Database? _database;

  DatabaseHelper._internal();

  Future<Database> get database async {
    if (_database != null) return _database!;
    _database = await _initDatabase();
    return _database!;
  }

  Future<Database> _initDatabase() async {
    String path = join(await getDatabasesPath(), 'saferoute_offline.db');
    return await openDatabase(
      path,
      version: 1,
      onCreate: _onCreate,
    );
  }

  Future<void> _onCreate(Database db, int version) async {
    // Routes Table
    await db.execute('''
      CREATE TABLE routes(
        id INTEGER PRIMARY KEY,
        local_id INTEGER,
        origin TEXT,
        destination TEXT,
        geometry TEXT,
        safety_score REAL,
        last_updated TEXT
      )
    ''');
    
    // Hotspots Table
    await db.execute('''
      CREATE TABLE hotspots(
        id INTEGER PRIMARY KEY,
        lat REAL,
        lng REAL,
        severity TEXT,
        type TEXT,
        last_updated TEXT
      )
    ''');

    // Offline Reports Table
    await db.execute('''
      CREATE TABLE offline_reports(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lat REAL,
        lng REAL,
        type TEXT,
        description TEXT,
        timestamp TEXT,
        synced INTEGER DEFAULT 0
      )
    ''');
  }

  Future<void> insertRoute(Map<String, dynamic> route) async {
    final db = await database;
    await db.insert(
      'routes',
      route,
      conflictAlgorithm: ConflictAlgorithm.replace,
    );
  }
}
