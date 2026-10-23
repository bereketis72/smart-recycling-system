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

  Future<Map<String, dynamic>> status() => get('status');
  Future<Map<String, dynamic>> events({int offset = 0}) =>
      get('events?offset=$offset');
  void close() => client.close();
}
