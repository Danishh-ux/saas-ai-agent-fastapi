import 'package:flutter/foundation.dart';

import '../models/chat_message.dart';
import '../services/chat_api.dart';
import '../services/session_store.dart';

/// Holds the chat state and talks to the API. The UI only listens and calls methods.
class ChatController extends ChangeNotifier {
  ChatController({required ChatApi api, required SessionStore sessionStore})
      : _api = api,
        _sessionStore = sessionStore;

  final ChatApi _api;
  final SessionStore _sessionStore;

  final List<ChatMessage> _messages = [];
  String? _sessionId;
  bool _isSending = false;
  bool _isLoadingHistory = false;

  List<ChatMessage> get messages => List.unmodifiable(_messages);
  bool get isSending => _isSending;
  bool get isLoadingHistory => _isLoadingHistory;
  bool get isEmpty => _messages.isEmpty;

  /// Loads (or creates) the session and restores earlier messages from the backend.
  Future<void> init() async {
    _isLoadingHistory = true;
    notifyListeners();
    _sessionId = await _sessionStore.loadOrCreate();
    try {
      _messages
        ..clear()
        ..addAll(await _api.fetchHistory(_sessionId!));
    } on ChatApiException {
      // No history is fine: the user can still start chatting.
    }
    _isLoadingHistory = false;
    notifyListeners();
  }

  Future<void> send(String text) async {
    final message = text.trim();
    if (message.isEmpty || _isSending) return;

    _sessionId ??= await _sessionStore.loadOrCreate();
    _messages.add(ChatMessage(role: MessageRole.user, content: message));
    _isSending = true;
    notifyListeners();

    try {
      final reply = await _api.sendMessage(sessionId: _sessionId!, message: message);
      _messages.add(ChatMessage(role: MessageRole.assistant, content: reply));
    } on ChatApiException catch (e) {
      _messages.add(ChatMessage(role: MessageRole.assistant, content: e.message, isError: true));
    } finally {
      _isSending = false;
      notifyListeners();
    }
  }

  /// Starts a fresh conversation with a new session id.
  Future<void> newConversation() async {
    _sessionId = await _sessionStore.reset();
    _messages.clear();
    notifyListeners();
  }
}
