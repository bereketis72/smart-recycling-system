import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:btu_monitor/api.dart';
import 'package:btu_monitor/main.dart';

Map<String, dynamic> event(String reason) => {
      'category': 'glass',
      'status': 'blocked',
      'reason': reason,
      'source': 'simulation',
      'received_at': '2026-10-28T10:00:00Z',
      'score': .99
    };
Map<String, dynamic> status(int fill, {int validFor = 15000}) => {
      'mode': 'demo',
      'online': true,
      'valid_for_ms': 15000,
      'full_threshold': 90,
      'bins': [
        {
          'category': 'glass',
          'sensor_ok': true,
          'stale': false,
          'fill_pct': fill,
          'valid_for_ms': validFor,
          'measurement_state': 'valid'
        }
      ]
    };

Future<void> mount(WidgetTester tester, MockClient client) async {
  await tester.binding.setSurfaceSize(const Size(1000, 1400));
  addTearDown(() => tester.binding.setSurfaceSize(null));
  await tester.pumpWidget(MaterialApp(
      home: MonitorPage(
          now: () => tester.binding.clock.now(),
          apiFactory: (url, device, key) =>
              BtuApi('http://localhost', device, key, client: client))));
  await tester.tap(find.text('Bağlan / güncelle'));
  await tester.pumpAndSettle();
}

void main() {
  testWidgets(
      'Local expiry hides measurement before next network poll and new data recovers',
      (tester) async {
    var fill = 25;
    final client = MockClient((request) async => http.Response(
        jsonEncode(request.url.path.endsWith('/status')
            ? status(fill, validFor: fill == 25 ? 1000 : 15000)
            : {'items': [], 'next_offset': null}),
        200));
    await mount(tester, client);
    expect(find.text('25%'), findsOneWidget);
    await tester.pump(const Duration(seconds: 2));
    await tester.pumpAndSettle();
    expect(find.text('25%'), findsNothing);
    expect(find.text('Ölçüm yok'), findsOneWidget);
    fill = 40;
    await tester.pump(const Duration(seconds: 3));
    await tester.pumpAndSettle();
    expect(find.text('40%'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
  });
  testWidgets('Older events do not stop live status polling', (tester) async {
    var fill = 25;
    var statusRequests = 0;
    final client = MockClient((request) async {
      if (request.url.path.endsWith('/status')) {
        statusRequests++;
        return http.Response(jsonEncode(status(fill)), 200);
      }
      final older = request.url.queryParameters['offset'] == '1';
      return http.Response(
          jsonEncode({
            'items': [event(older ? 'bin_full' : 'uncertain_prediction')],
            'next_offset': older ? null : 1
          }),
          200);
    });
    await mount(tester, client);
    expect(find.textContaining('Model sonucu belirsiz'), findsOneWidget);
    await tester.tap(find.text('Daha eski kayıtlar'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Bölme dolu'), findsOneWidget);
    final previous = statusRequests;
    fill = 45;
    await tester.pump(const Duration(seconds: 5));
    await tester.pumpAndSettle();
    expect(statusRequests, greaterThan(previous));
    expect(find.text('45%'), findsOneWidget);
    expect(find.textContaining('Bölme dolu'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
  });
  testWidgets(
      'Paging auth failure clears stale data and automatic poll recovers',
      (tester) async {
    var unauthorized = false;
    final client = MockClient((request) async {
      if (unauthorized) return http.Response('{}', 401);
      return http.Response(
          jsonEncode(request.url.path.endsWith('/status')
              ? status(35)
              : {
                  'items': [event('bin_full')],
                  'next_offset': 1
                }),
          200);
    });
    await mount(tester, client);
    expect(find.text('35%'), findsOneWidget);
    unauthorized = true;
    await tester.tap(find.text('Daha eski kayıtlar'));
    await tester.pumpAndSettle();
    expect(find.text('35%'), findsNothing);
    expect(find.textContaining('Bölme dolu'), findsNothing);
    expect(find.text('Güncel veri yok'), findsOneWidget);
    unauthorized = false;
    await tester.pump(const Duration(seconds: 5));
    await tester.pumpAndSettle();
    expect(find.text('35%'), findsOneWidget);
    expect(find.textContaining('Bölme dolu'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
  });
}
