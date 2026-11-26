# Nova AI – Flutter client

Cross-platform chat app (Android, iOS, web, Windows) for the Nova AI support agent.
See the [main README](../README.md) for the full project.

```bash
flutter pub get
flutter run -d chrome --dart-define=API_BASE_URL=http://localhost:8000
# Android emulator: --dart-define=API_BASE_URL=http://10.0.2.2:8000
flutter test
```

## Structure

```
lib/
├── config.dart              # API URL (--dart-define) and suggested questions
├── models/chat_message.dart
├── services/
│   ├── chat_api.dart        # HTTP client for POST /chat and GET /history
│   └── session_store.dart   # Session id kept on the device (shared_preferences)
├── state/chat_controller.dart  # ChangeNotifier holding chat state
└── ui/
    ├── chat_screen.dart
    └── widgets/             # message bubble, typing indicator
```
