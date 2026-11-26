enum MessageRole { user, assistant }

class ChatMessage {
  const ChatMessage({
    required this.role,
    required this.content,
    this.isError = false,
  });

  final MessageRole role;
  final String content;

  /// True for local errors (e.g. no connection) so the UI can style them differently.
  final bool isError;

  bool get isUser => role == MessageRole.user;

  factory ChatMessage.fromJson(Map<String, dynamic> json) => ChatMessage(
        role: json['role'] == 'user' ? MessageRole.user : MessageRole.assistant,
        content: json['content'] as String? ?? '',
      );
}
