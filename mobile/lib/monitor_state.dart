const reasonLabels = {
  'accepted': 'Ayrıldı',
  'low_score': 'Model skoru düşük',
  'uncertain_prediction': 'Model sonucu belirsiz',
  'bin_full': 'Bölme dolu',
  'sensor_invalid': 'Sensör geçersiz',
  'camera_timeout': 'Kamera zaman aşımı',
  'camera_error': 'Kamera hatası',
  'not_calibrated': 'Kalibrasyon bekliyor',
  'input_not_clear': 'Giriş henüz boşalmadı',
};

num _ttl(dynamic value) =>
    value is num && value.isFinite ? value.clamp(0, 15000) : 15000;

Map<String, dynamic>? visibleStatus(
    Map<String, dynamic>? status, Duration elapsed) {
  if (status == null) return null;
  final age = elapsed.isNegative ? 0 : elapsed.inMilliseconds;
  final online = status['online'] == true && age < _ttl(status['valid_for_ms']);
  final bins = (status['bins'] as List<dynamic>? ?? []).map((raw) {
    final bin = Map<String, dynamic>.from(raw as Map);
    final fill = bin['fill_pct'];
    final finite = fill is num && fill.isFinite && fill >= 0 && fill <= 100;
    final expired = !online ||
        (finite &&
            bin['sensor_ok'] == true &&
            bin['stale'] == false &&
            age >= _ttl(bin['valid_for_ms']));
    final valid =
        finite && bin['sensor_ok'] == true && bin['stale'] == false && !expired;
    return <String, dynamic>{
      ...bin,
      'fill_pct': valid ? fill : null,
      'stale': bin['stale'] == true || expired,
      'measurement_state': valid
          ? 'valid'
          : ['missing', 'clock_error'].contains(bin['measurement_state'])
              ? bin['measurement_state']
              : expired
                  ? 'stale'
                  : bin['measurement_state'] ?? 'invalid',
    };
  }).toList();
  return {...status, 'online': online, 'bins': bins};
}

String measurementLabel(Map<dynamic, dynamic> bin, num fullThreshold) {
  if (bin['measurement_state'] == 'missing') return 'Ölçüm yok';
  if (bin['measurement_state'] == 'clock_error') return 'Ölçüm zamanı tutarsız';
  if (bin['stale'] == true) return 'Ölçüm eski / veri yok';
  if (bin['sensor_ok'] != true) return 'Sensör geçersiz';
  final fill = bin['fill_pct'];
  if (fill is! num) return 'Ölçüm yok';
  return fill >= fullThreshold ? 'Bölme dolu' : 'Güncel ölçüm';
}
