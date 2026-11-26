import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:nova_ai/models/chat_message.dart';
import 'package:nova_ai/services/chat_api.dart';
import 'package:nova_ai/services/session_store.dart';
import 'package:nova_ai/state/chat_controller.dart';
import 'package:shared_preferences/shared_preferences.dart';

ChatController buildController(MockClientHandler handler) => ChatController(
      api: ChatApi(baseUrl: 'http://test', client: MockClient(handler)),
      sessionStore: SessionStore(),
    );

void main() {
  setUp(() => SharedPreferences.setMockInitialValues({}));

  test('init restores history from the backend', () async {
    final controller = buildController((_) async => http.Response(
          jsonEncode([
            {'role': 'user', 'content': 'Earlier question'},
          ]),
          200,
        ));

    await controller.init();

    expect(controller.messages.single.content, 'Earlier question');
    expect(controller.isLoadingHistory, isFalse);
  });

  test('send adds user message then assistant reply', () async {
    final controller = buildController(
      (_) async => http.Response(jsonEncode({'session_id': 'x', 'response': 'Answer'}), 200),
    );

    await controller.send('  Question  ');

    expect(controller.messages.map((m) => m.content), ['Question', 'Answer']);
    expect(controller.messages.last.role, MessageRole.assistant);
    expect(controller.isSending, isFalse);
  });

  test('send ignores blank input', () async {
    final controller = buildController((_) async => fail('should not call the API'));

    await controller.send('   ');

    expect(controller.messages, isEmpty);
  });

  test('API failure shows an error message instead of crashing', () async {
    final controller = buildController((_) async => http.Response('down', 503));

    await controller.send('Hello');

    expect(controller.messages.last.isError, isTrue);
  });

  test('newConversation clears messages and changes session id', () async {
    final controller = buildController(
      (_) async => http.Response(jsonEncode({'session_id': 'x', 'response': 'Hi'}), 200),
    );
    await controller.send('Hello');
    final prefs = await SharedPreferences.getInstance();
    final oldId = prefs.getString('nova_session_id');

    await controller.newConversation();

    expect(controller.messages, isEmpty);
    expect(prefs.getString('nova_session_id'), isNot(oldId));
  });
}
