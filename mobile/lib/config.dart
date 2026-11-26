/// Backend URL. Override at build time:
///   flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000   (Android emulator)
const String apiBaseUrl = String.fromEnvironment(
  'API_BASE_URL',
  defaultValue: 'http://localhost:8000',
);

/// Shown as tappable chips on an empty chat so users know what to ask.
const List<String> suggestedQuestions = [
  'How do I report a phishing email?',
  'How do I set up campus Wi-Fi?',
  'Can I pay with Apple Pay?',
  'How do I track my order?',
];
