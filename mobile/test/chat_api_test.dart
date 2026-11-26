import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:nova_ai/models/chat_message.dart';
import 'package:nova_ai/services/chat_api.dart';

void main() {
  test('sendMessage posts session id and message, returns reply', () async {
    late Map<String, dynamic> sentBody;
    final api = ChatApi(
      baseUrl: 'http://test',
      client: MockClient((request) async {
        expect(request.url.toString(), 'http://test/chat');
        sentBody = jsonDecode(request.body) as Map<String, dynamic>;
        return http.Response(jsonEncode({'session_id': 's1', 'response': 'Hello!'}), 200);
      }),
    );

    final reply = await api.sendMessage(sessionId: 's1', message: 'Hi');

    expect(reply, 'Hello!');
    expect(sentBody, {'session_id': 's1', 'message': 'Hi'});
  });

  test('fetchHistory parses messages', () async {
    final api = ChatApi(
      baseUrl: 'http://test',
      client: MockClient((request) async => http.Response(
            jsonEncode([
              {'role': 'user', 'content': 'Hi'},
              {'role': 'assistant', 'content': 'Hello'},
            ]),
            200,
          )),
    );

    final history = await api.fetchHistory('s1');

    expect(history.map((m) => m.role), [MessageRole.user, MessageRole.assistant]);
    expect(history.last.content, 'Hello');
  });

  test('non-200 response throws ChatApiException', () async {
    final api = ChatApi(
      baseUrl: 'http://test',
      client: MockClient((_) async => http.Response('boom', 500)),
    );

    expect(api.sendMessage(sessionId: 's1', message: 'Hi'), throwsA(isA<ChatApiException>()));
  });

  test('network failure throws ChatApiException', () async {
    final api = ChatApi(
      baseUrl: 'http://test',
      client: MockClient((_) async => throw http.ClientException('offline')),
    );

    expect(api.fetchHistory('s1'), throwsA(isA<ChatApiException>()));
  });
}
