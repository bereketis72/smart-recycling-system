import 'dart:async';
import 'package:flutter/material.dart';
import 'api.dart';
import 'monitor_state.dart';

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
  const MonitorPage({super.key, this.apiFactory, this.now});
  final BtuApiFactory? apiFactory;
  final DateTime Function()? now;
  @override
  State<MonitorPage> createState() => _MonitorPageState();
}

class _MonitorPageState extends State<MonitorPage> {
  final url = TextEditingController(text: defaultServerUrl());
  final device = TextEditingController(text: 'btu-simulator');
  final keyField = TextEditingController(text: 'local-demo-key');
  BtuApi? api;
  Timer? timer;
  Timer? freshnessTimer;
  DateTime? fetchedAt;
  bool browsingHistory = false;
  DateTime get now => widget.now?.call() ?? DateTime.now();
  Map<String, dynamic>? status;
  List<dynamic> history = [];
  String? error;
  bool busy = false;
  int? nextOffset;

  void connect() {
    if (busy) return;
    timer?.cancel();
    freshnessTimer?.cancel();
    api?.close();
    api = (widget.apiFactory ?? BtuApi.new)(
        url.text.trim(), device.text.trim(), keyField.text);
    setState(() {
      status = null;
      history = [];
      error = null;
      nextOffset = null;
      browsingHistory = false;
      fetchedAt = null;
    });
    refresh();
    timer = Timer.periodic(const Duration(seconds: 5), (_) => refresh());
    freshnessTimer = Timer.periodic(const Duration(seconds: 1), (_) {
      if (mounted && status != null) setState(() {});
    });
  }

  Future<void> refresh() async {
    if (busy || api == null) return;
    setState(() => busy = true);
    try {
      final requestStartedAt = now;
      final includeHistory = !browsingHistory;
      final results = await Future.wait([
        api!.status(),
        if (includeHistory) api!.events(),
      ], eagerError: true);
      if (!mounted) return;
      setState(() {
        status = results[0];
        fetchedAt = requestStartedAt;
        if (includeHistory) {
          history = results[1]['items'] as List<dynamic>;
          nextOffset = results[1]['next_offset'] as int?;
        }
        error = null;
      });
    } catch (e) {
      if (mounted) {
        setState(() {
          error = e.toString();
          status = null;
          history = [];
          nextOffset = null;
          fetchedAt = null;
          browsingHistory = false;
        });
      }
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> older() async {
    if (busy || nextOffset == null || api == null) return;
    setState(() => busy = true);
    try {
      final page = await api!.events(offset: nextOffset!);
      if (mounted) {
        setState(() {
          history.addAll(page['items'] as List<dynamic>);
          nextOffset = page['next_offset'] as int?;
          browsingHistory = true;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          error = e.toString();
          status = null;
          history = [];
          nextOffset = null;
          fetchedAt = null;
          browsingHistory = false;
        });
      }
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  void dispose() {
    timer?.cancel();
    freshnessTimer?.cancel();
    api?.close();
    url.dispose();
    device.dispose();
    keyField.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final shown = visibleStatus(
        status,
        fetchedAt == null
            ? const Duration(seconds: 15)
            : now.difference(fetchedAt!));
    final bins = shown?['bins'] as List<dynamic>? ?? [];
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
                  child: Text(shown == null
                      ? 'Güncel veri yok'
                      : '${shown['mode'] == 'demo' ? 'Simülasyon · ' : ''}${shown['online'] == true ? 'Veri geliyor' : 'Çevrimdışı'}')),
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
                                      ? 'Ölçüm yok'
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
                              Text(measurementLabel(
                                  bin as Map, shown!['full_threshold'] as num)),
                            ]))),
              const SizedBox(height: 20),
              Text('Ayırma geçmişi',
                  style: Theme.of(context).textTheme.titleLarge),
              if (history.isEmpty)
                const ListTile(title: Text('Henüz kayıt yok')),
              for (final event in history)
                ListTile(
                    title: Text(
                        '${labels[event['category']] ?? '—'} · ${event['status'] == 'sorted' ? 'Ayrıldı' : event['status'] == 'error' ? 'Hata' : 'Engellendi'}'),
                    subtitle: Text(
                        '${reasonLabels[event['reason']] ?? event['reason']} · ${event['source'] == 'simulation' ? 'Simülasyon' : 'Cihaz'}\n${event['received_at']}'),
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
