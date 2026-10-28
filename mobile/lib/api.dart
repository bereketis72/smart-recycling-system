import 'dart:convert';
import 'package:http/http.dart' as http;

class BtuApi {
  final String baseUrl;
  final String device;
  final String key;
  final http.Client client;
  BtuApi(this.baseUrl, this.device, this.key, {http.Client? client})
      : client = client ?? http.Client();

  Future<Map<String, dynamic>> get(String suffix) async {
    final base = baseUrl.replaceAll(RegExp(r'/+$'), '');
    final uri = Uri.parse(
        '$base/api/v1/devices/${Uri.encodeComponent(device)}/$suffix');
    if (uri.scheme != 'http' && uri.scheme != 'https') {
      throw const FormatException('Geçerli HTTP/HTTPS sunucu adresi gerekli');
    }
    final response = await client.get(uri,
        headers: {'X-Device-Key': key}).timeout(const Duration(seconds: 5));
    if (response.statusCode == 401) {
      throw Exception('Cihaz veya anahtar geçersiz');
    }
    if (response.statusCode != 200) {
      throw Exception('Sunucu yanıtı: ${response.statusCode}');
    }
    final body = jsonDecode(utf8.decode(response.bodyBytes));
    if (body is! Map<String, dynamic>) {
      throw const FormatException('Geçersiz sunucu yanıtı');
    }
    return body;
  }

  Future<Map<String, dynamic>> status() async {
    final data = await get('status');
    if (data['online'] is! bool || data['bins'] is! List) {
      throw const FormatException('Geçersiz durum yanıtı');
    }
    data['full_threshold'] ??= 90;
    final threshold = data['full_threshold'];
    if (threshold is! num ||
        !threshold.isFinite ||
        threshold < 0 ||
        threshold > 100) {
      throw const FormatException('Geçersiz doluluk eşiği');
    }
    for (final bin in data['bins'] as List) {
      if (bin is! Map ||
          bin['category'] is! String ||
          bin['sensor_ok'] is! bool ||
          bin['stale'] is! bool) {
        throw const FormatException('Geçersiz bölme yanıtı');
      }
      final fill = bin['fill_pct'];
      if (fill != null &&
          (fill is! num || !fill.isFinite || fill < 0 || fill > 100)) {
        throw const FormatException('Geçersiz ölçüm yanıtı');
      }
    }
    return data;
  }

  Future<Map<String, dynamic>> events({int offset = 0}) async {
    final data = await get('events?offset=$offset');
    final next = data['next_offset'];
    if (data['items'] is! List ||
        (next != null && (next is! int || next < 0))) {
      throw const FormatException('Geçersiz geçmiş yanıtı');
    }
    for (final event in data['items'] as List) {
      if (event is! Map ||
          event['reason'] is! String ||
          event['status'] is! String) {
        throw const FormatException('Geçersiz olay yanıtı');
      }
      final score = event['score'];
      if (score != null &&
          (score is! num || !score.isFinite || score < 0 || score > 1)) {
        throw const FormatException('Geçersiz olay skoru');
      }
    }
    return data;
  }

  void close() => client.close();
}
