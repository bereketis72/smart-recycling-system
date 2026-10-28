import 'package:flutter_test/flutter_test.dart';
import 'package:btu_monitor/monitor_state.dart';

Map<String, dynamic> fixture() => {
      'online': true,
      'valid_for_ms': 15000,
      'bins': [
        {
          'category': 'glass',
          'sensor_ok': true,
          'stale': false,
          'fill_pct': 40,
          'valid_for_ms': 1000,
          'measurement_state': 'valid'
        }
      ]
    };

void main() {
  test('Local expiry hides percentages without a server response', () {
    final raw = fixture();
    expect(visibleStatus(raw, Duration.zero)!['bins'][0]['fill_pct'], 40);
    final expired = visibleStatus(raw, const Duration(seconds: 1))!['bins'][0];
    expect(expired['fill_pct'], isNull);
    expect(expired['stale'], true);
    expect(raw['bins'][0]['fill_pct'], 40);
  });
  test('Invalid and stale data cannot show supplied old percentages', () {
    for (final extra in [
      {'sensor_ok': false},
      {'stale': true},
      {'fill_pct': '40'}
    ]) {
      final raw = fixture();
      (raw['bins'][0] as Map).addAll(extra);
      expect(visibleStatus(raw, Duration.zero)!['bins'][0]['fill_pct'], isNull);
    }
  });
  test('Fault and no measurement have distinct labels', () {
    expect(measurementLabel({'measurement_state': 'missing'}, 90), 'Ölçüm yok');
    expect(measurementLabel({'measurement_state': 'clock_error'}, 90),
        'Ölçüm zamanı tutarsız');
    expect(
        measurementLabel(
            {'sensor_ok': false, 'stale': false, 'fill_pct': null}, 90),
        'Sensör geçersiz');
    expect(reasonLabels['uncertain_prediction'], 'Model sonucu belirsiz');
  });
}
