import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:btu_monitor/api.dart';
import 'package:btu_monitor/main.dart';

void main() {
  testWidgets('Geçersiz/eski ölçüm gösterimi ve bağlantı hatasında temizleme',
      (tester) async {
    await tester.binding.setSurfaceSize(const Size(390, 844));
    addTearDown(() => tester.binding.setSurfaceSize(null));
    var unauthorized = false;
    final client = MockClient((request) async {
      if (unauthorized) return http.Response('{}', 401);
      final data = request.url.path.endsWith('/status')
          ? {
              'mode': 'demo',
              'online': true,
              'full_threshold': 90,
              'bins': [
                {
                  'category': 'glass',
                  'sensor_ok': true,
                  'stale': false,
                  'fill_pct': 25
                },
                {
                  'category': 'metal',
                  'sensor_ok': false,
                  'stale': false,
                  'fill_pct': null
                },
                {
                  'category': 'plastic',
                  'sensor_ok': true,
                  'stale': true,
                  'fill_pct': null
                },
              ]
            }
          : {
              'items': [
                {
                  'category': 'glass',
                  'status': 'sorted',
                  'reason': 'accepted',
                  'source': 'simulation',
                  'received_at': '2026-10-05T12:00:00Z',
                  'score': .95
                }
              ],
              'next_offset': null
            };
      return http.Response(jsonEncode(data), 200,
          headers: {'content-type': 'application/json'});
    });
    await tester.pumpWidget(MaterialApp(
        home: MonitorPage(
            apiFactory: (url, device, key) =>
                BtuApi('http://localhost:8768', device, key, client: client))));
    await tester.tap(find.text('Bağlan / güncelle'));
    await tester.pumpAndSettle();
    expect(find.text('25%'), findsOneWidget);
    final scrollable = find
        .descendant(
            of: find.byType(ListView), matching: find.byType(Scrollable))
        .first;
    await tester.scrollUntilVisible(find.text('Sensör geçersiz'), 150,
        scrollable: scrollable);
    expect(find.text('Sensör geçersiz'), findsOneWidget);
    await tester.scrollUntilVisible(find.text('Ölçüm eski / veri yok'), 150,
        scrollable: scrollable);
    expect(find.text('Ölçüm eski / veri yok'), findsOneWidget);
    await tester.scrollUntilVisible(find.text('Cam · Ayrıldı'), 150,
        scrollable: scrollable);
    expect(find.text('Cam · Ayrıldı'), findsOneWidget);
    unauthorized = true;
    await tester.pump(const Duration(seconds: 5));
    await tester.pumpAndSettle();
    expect(find.text('25%'), findsNothing);
    expect(find.text('Cam · Ayrıldı'), findsNothing);
    await tester.scrollUntilVisible(find.text('Güncel veri yok'), -150,
        scrollable: scrollable);
    expect(find.text('Güncel veri yok'), findsOneWidget);
    expect(find.textContaining('Cihaz veya anahtar geçersiz'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
  });
}
