import 'dart:async';
import 'package:flutter/material.dart';
import 'api.dart';

void main() => runApp(const BtuApp());
const labels = {
  'glass': 'Cam',
  'metal': 'Metal',
  'plastic': 'Plastik',
  'paper': 'Kağıt',
  'other': 'Diğer'
};
typedef BtuApiFactory = BtuApi Function(String url, String device, String key);

String defaultServerUrl() {
  const configured = String.fromEnvironment('BTU_API_URL');
  if (configured.isNotEmpty) return configured;
  if (Uri.base.scheme == 'http' || Uri.base.scheme == 'https') {
    return Uri.base.origin;
  }
  return '';
}

class BtuApp extends StatelessWidget {
  const BtuApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
      title: 'BTU',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
          brightness: Brightness.dark,
          colorSchemeSeed: const Color(0xff80e8bc),
          useMaterial3: true),
      home: const MonitorPage());
}

class MonitorPage extends StatefulWidget {
  const MonitorPage({super.key, this.apiFactory});
  final BtuApiFactory? apiFactory;
  @override
  State<MonitorPage> createState() => _MonitorPageState();
}

class _MonitorPageState extends State<MonitorPage> {
  final url = TextEditingController(text: defaultServerUrl());
  final device = TextEditingController(text: 'btu-simulator');
  final keyField = TextEditingController(text: 'local-demo-key');
  BtuApi? api;
  Timer? timer;
  Map<String, dynamic>? status;
  List<dynamic> history = [];
  String? error;
  bool busy = false;
  int? nextOffset;

  void connect() {
    if (busy) return;
    timer?.cancel();
    api?.close();
    api = (widget.apiFactory ?? BtuApi.new)(
        url.text.trim(), device.text.trim(), keyField.text);
    setState(() {
      status = null;
      history = [];
      error = null;
      nextOffset = null;
    });
    refresh();
    timer = Timer.periodic(const Duration(seconds: 5), (_) => refresh());
  }

  Future<void> refresh() async {
    if (busy || api == null) return;
    setState(() => busy = true);
    try {
      final results = await Future.wait([api!.status(), api!.events()]);
      if (!mounted) return;
      setState(() {
        status = results[0];
        history = results[1]['items'] as List<dynamic>;
        nextOffset = results[1]['next_offset'] as int?;
        error = null;
      });
    } catch (e) {
      if (mounted) {
        setState(() {
          error = e.toString();
          status = null;
          history = [];
          nextOffset = null;
        });
      }
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> older() async {
    if (busy || nextOffset == null || api == null) return;
    timer?.cancel();
    setState(() => busy = true);
    try {
      final page = await api!.events(offset: nextOffset!);
      if (mounted) {
        setState(() {
          history.addAll(page['items'] as List<dynamic>);
          nextOffset = page['next_offset'] as int?;
        });
      }
    } catch (e) {
      if (mounted) setState(() => error = e.toString());
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  void dispose() {
    timer?.cancel();
    api?.close();
    url.dispose();
    device.dispose();
    keyField.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final bins = status?['bins'] as List<dynamic>? ?? [];
    return Scaffold(
        appBar: AppBar(title: const Text('BTU · Cihaz takibi')),
        body: RefreshIndicator(
            onRefresh: refresh,
            child: ListView(padding: const EdgeInsets.all(20), children: [
              const Text('Beş bölmenin doluluğu ve ayırma geçmişi'),
              TextField(
                  controller: url,
                  keyboardType: TextInputType.url,
                  autocorrect: false,
                  decoration: const InputDecoration(
                      labelText: 'Sunucu adresi',
                      hintText: 'http://bilgisayarın-yerel-IP-adresi:8768')),
              TextField(
                  controller: device,
                  decoration: const InputDecoration(labelText: 'Cihaz')),
              TextField(
                  controller: keyField,
                  obscureText: true,
                  decoration:
                      const InputDecoration(labelText: 'Cihaz anahtarı')),
              const SizedBox(height: 12),
              FilledButton(
                  onPressed: busy ? null : connect,
                  child: const Text('Bağlan / güncelle')),
              if (busy) const LinearProgressIndicator(),
              if (error != null)
                Padding(
                    padding: const EdgeInsets.symmetric(vertical: 12),
                    child: Text(error!,
                        style: const TextStyle(color: Colors.orange))),
              Padding(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  child: Text(status == null
                      ? 'Güncel veri yok'
                      : '${status!['mode'] == 'demo' ? 'Simülasyon · ' : ''}${status!['online'] == true ? 'Veri geliyor' : 'Çevrimdışı'}')),
              for (final bin in bins)
                Card(
                    child: Padding(
                        padding: const EdgeInsets.all(16),
                        child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                  labels[bin['category']] ??
                                      bin['category'].toString(),
                                  style:
                                      Theme.of(context).textTheme.titleLarge),
                              Text(
                                  bin['fill_pct'] == null
                                      ? '—'
                                      : '${(bin['fill_pct'] as num).round()}%',
                                  style: Theme.of(context)
                                      .textTheme
                                      .headlineMedium),
                              LinearProgressIndicator(
                                  value: bin['fill_pct'] == null
                                      ? 0
                                      : (bin['fill_pct'] as num).toDouble() /
                                          100),
                              const SizedBox(height: 8),
                              Text(bin['stale'] == true
                                  ? 'Ölçüm eski / veri yok'
                                  : bin['sensor_ok'] != true
                                      ? 'Sensör geçersiz'
                                      : (bin['fill_pct'] as num) >=
                                              (status!['full_threshold'] as num)
                                          ? 'Bölme dolu'
                                          : 'Güncel ölçüm'),
                            ]))),
              const SizedBox(height: 20),
              Text('Ayırma geçmişi',
                  style: Theme.of(context).textTheme.titleLarge),
              if (history.isEmpty)
                const ListTile(title: Text('Henüz kayıt yok')),
              for (final event in history)
                ListTile(
                    title: Text(
                        '${labels[event['category']] ?? '—'} · ${event['status'] == 'sorted' ? 'Ayrıldı' : 'Engellendi'}'),
                    subtitle: Text(
                        '${event['reason']} · ${event['source'] == 'simulation' ? 'Simülasyon' : 'Cihaz'}\n${event['received_at']}'),
                    trailing: Text(event['score'] == null
                        ? '—'
                        : (event['score'] as num).toStringAsFixed(3))),
              if (nextOffset != null)
                TextButton(
                    onPressed: busy ? null : older,
                    child: const Text('Daha eski kayıtlar')),
            ])));
  }
}
