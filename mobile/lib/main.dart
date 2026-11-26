import 'package:material_ui/material_ui.dart';

import 'config.dart';
import 'services/chat_api.dart';
import 'services/session_store.dart';
import 'state/chat_controller.dart';
import 'ui/chat_screen.dart';

void main() {
  final controller = ChatController(
    api: ChatApi(baseUrl: apiBaseUrl),
    sessionStore: SessionStore(),
  )..init();
  runApp(NovaApp(controller: controller));
}

class NovaApp extends StatelessWidget {
  const NovaApp({super.key, required this.controller});

  final ChatController controller;

  @override
  Widget build(BuildContext context) {
    const seed = Color(0xFF4F46E5);
    return MaterialApp(
      title: 'Nova AI Support',
      debugShowCheckedModeBanner: false,
      themeMode: ThemeMode.system,
      theme: ThemeData(colorSchemeSeed: seed, useMaterial3: true),
      darkTheme: ThemeData(colorSchemeSeed: seed, useMaterial3: true, brightness: Brightness.dark),
      home: ChatScreen(controller: controller),
    );
  }
}
