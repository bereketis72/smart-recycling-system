import 'dart:convert';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:btu_monitor/api.dart';

void main() {
  test('Cihaz anahtarı gönderilir ve durum okunur', () async {
    final api = BtuApi('http://localhost:8767', 'btu-simulator', 'test-key',
        client: MockClient((request) async {
      expect(request.headers['X-Device-Key'], 'test-key');
      expect(request.url.path, '/api/v1/devices/btu-simulator/status');
      return http.Response('{"online":true,"bins":[]}', 200);
    }));
    expect((await api.status())['online'], true);
    api.close();
  });
  test('Yetkisiz yanıt sessizce veri sayılmaz', () async {
    final api = BtuApi('http://localhost:8767', 'device', 'bad',
        client: MockClient((_) async => http.Response('{}', 401)));
    await expectLater(api.status(), throwsException);
    api.close();
  });
  test('Malformed percentages are rejected before rendering', () async {
    final api = BtuApi('http://localhost:8767', 'device', 'key',
        client: MockClient((_) async => http.Response(
            jsonEncode({
              'online': true,
              'bins': [
                {
                  'category': 'glass',
                  'sensor_ok': true,
                  'stale': false,
                  'fill_pct': '80'
                }
              ]
            }),
            200)));
    await expectLater(api.status(), throwsFormatException);
    api.close();
  });
}
