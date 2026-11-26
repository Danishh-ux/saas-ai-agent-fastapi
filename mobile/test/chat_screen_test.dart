import 'dart:async';
import 'dart:convert';

import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:nova_ai/main.dart';
import 'package:nova_ai/services/chat_api.dart';
import 'package:nova_ai/services/session_store.dart';
import 'package:nova_ai/state/chat_controller.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  setUp(() => SharedPreferences.setMockInitialValues({}));

  testWidgets('shows suggestions, sends a message and shows the reply', (tester) async {
    final reply = Completer<http.Response>();
    final controller = ChatController(
      api: ChatApi(
        baseUrl: 'http://test',
        client: MockClient((request) {
          if (request.method == 'GET') return Future.value(http.Response('[]', 200));
          return reply.future;
        }),
      ),
      sessionStore: SessionStore(),
    );
    await controller.init();

    await tester.pumpWidget(NovaApp(controller: controller));
    expect(find.text('How do I track my order?'), findsOneWidget);

    await tester.enterText(find.byKey(const Key('chat_input')), 'Where is my order?');
    await tester.tap(find.byKey(const Key('send_button')));
    await tester.pump();

    expect(find.text('Where is my order?'), findsOneWidget);
    expect(find.byKey(const Key('typing_indicator')), findsOneWidget);

    reply.complete(http.Response(jsonEncode({'session_id': 'x', 'response': 'Use the tracking link.'}), 200));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 300));

    expect(find.text('Use the tracking link.'), findsOneWidget);
    expect(find.byKey(const Key('typing_indicator')), findsNothing);
  });
}
