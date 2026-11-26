import 'dart:math';

import 'package:shared_preferences/shared_preferences.dart';

/// Keeps one session id on the device so the conversation survives app restarts.
class SessionStore {
  static const _key = 'nova_session_id';

  Future<String> loadOrCreate() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_key) ?? await _saveNew(prefs);
  }

  Future<String> reset() async => _saveNew(await SharedPreferences.getInstance());

  Future<String> _saveNew(SharedPreferences prefs) async {
    final id = generateSessionId();
    await prefs.setString(_key, id);
    return id;
  }

  static String generateSessionId([Random? random]) {
    final rng = random ?? Random.secure();
    final hex = List.generate(16, (_) => rng.nextInt(256).toRadixString(16).padLeft(2, '0')).join();
    return 'mobile-$hex';
  }
}
