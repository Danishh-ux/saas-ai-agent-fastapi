import 'dart:convert';

import 'package:http/http.dart' as http;

import '../models/chat_message.dart';

class ChatApiException implements Exception {
  ChatApiException(this.message);
  final String message;

  @override
  String toString() => message;
}

/// Talks to the FastAPI backend (`POST /chat`, `GET /history/{id}`).
class ChatApi {
  ChatApi({required this.baseUrl, http.Client? client, this.timeout = const Duration(seconds: 60)})
      : _client = client ?? http.Client();

  final String baseUrl;
  final http.Client _client;
  final Duration timeout;

  Future<String> sendMessage({required String sessionId, required String message}) async {
    final response = await _call(() => _client.post(
          Uri.parse('$baseUrl/chat'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'session_id': sessionId, 'message': message}),
        ));
    final body = jsonDecode(utf8.decode(response.bodyBytes)) as Map<String, dynamic>;
    return body['response'] as String? ?? '';
  }

  Future<List<ChatMessage>> fetchHistory(String sessionId) async {
    final response = await _call(
      () => _client.get(Uri.parse('$baseUrl/history/${Uri.encodeComponent(sessionId)}')),
    );
    final body = jsonDecode(utf8.decode(response.bodyBytes)) as List<dynamic>;
    return body.map((e) => ChatMessage.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<http.Response> _call(Future<http.Response> Function() request) async {
    final http.Response response;
    try {
      response = await request().timeout(timeout);
    } catch (_) {
      throw ChatApiException('Could not reach Nova. Check your connection and try again.');
    }
    if (response.statusCode != 200) {
      throw ChatApiException('Server error (${response.statusCode}). Please try again.');
    }
    return response;
  }
}
