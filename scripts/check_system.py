"""Real INT8 inference, control simulation, loopback HTTP and MSSQL failure rehearsal.

The fault injection middleware exists only in this test server, not the production API.
No hardware, motor commands, LAN listeners or database DDL are used.
"""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'data/system_check.json'
KEY = 'btu-integration-local-test-key-2026'
BASE = 'http://127.0.0.1:8870'


def serve(device):
    import uvicorn
    from fastapi.responses import JSONResponse
    from fastapi.staticfiles import StaticFiles
    from backend.app import create_app
    config = json.loads((ROOT / 'data/mssql_dev_config.json').read_text())
    app = create_app(keys={device: KEY}, connection_string=config['connection_string'])

    @app.middleware('http')
    async def lost_ack(request, call_next):
        response = await call_next(request)
        if request.headers.get('X-BTU-Test-Fault') == 'lost-ack' and response.status_code == 200:
            return JSONResponse({'detail': 'test: committed but receipt unavailable'}, status_code=503)
        return response

    app.mount('/mobile', StaticFiles(directory=ROOT / 'mobile/build/web', html=True))
    print(f'Integration preview PID={os.getpid()} device={device} URL={BASE}/mobile/', flush=True)
    uvicorn.run(app, host='127.0.0.1', port=8870, log_level='warning')


def run():
    import numpy as np
    import requests
    from ml.predict import Classifier
    from ml.decision_bridge import DecisionBridge
    report = {'hardware_tested': False, 'storage': 'mssql', 'checks': [],
              'device_id': 'btu-e2e-' + uuid4().hex[:12], 'url': BASE}
    device = report['device_id']
    headers = {'X-Device-Key': KEY}
    process = None
    log = (ROOT / 'data/system_test_server.log').open('w', encoding='utf-8')

    def checked(name, condition):
        if not condition:
            raise AssertionError(name)
        report['checks'].append(name)
        print('PASS', name, flush=True)

    def start():
        nonlocal process
        process = subprocess.Popen([sys.executable, '-m', 'scripts.check_system', '--serve', device],
                                   cwd=ROOT, stdout=log, stderr=log)
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError('Test API failed to start; see system_test_server.log')
            try:
                if requests.get(BASE + '/health', timeout=.5).status_code == 200:
                    return
            except requests.RequestException:
                pass
            time.sleep(.15)
        raise TimeoutError('Test API startup timeout')

    def stop():
        nonlocal process
        if process and process.poll() is None:
            process.terminate()
            process.wait(timeout=10)
        process = None

    def post(kind, body, fault=False):
        return requests.post(BASE + '/api/v1/' + kind, json=body,
                             headers={**headers, **({'X-BTU-Test-Fault': 'lost-ack'} if fault else {})}, timeout=5)

    def events():
        response = requests.get(BASE + f'/api/v1/devices/{device}/events', headers=headers, timeout=5)
        response.raise_for_status()
        return response.json()['items']

    def status():
        response = requests.get(BASE + f'/api/v1/devices/{device}/status', headers=headers, timeout=5)
        response.raise_for_status()
        return response.json()

    def payload(event):
        body = {k: v for k, v in event.items() if k not in ('trace', 'bins', 'device_validated')}
        body.update(source='simulation', device_id=device)
        return body

    def telemetry(category, fill=20., valid=True):
        return dict(schema_version=1, measurement_id=str(uuid4()), device_id=device, timestamp=None,
                    source='simulation', category=category, sensor_ok=valid,
                    distance_cm=30-25*fill/100 if valid else None, fill_pct=fill if valid else None)

    try:
        classifier = Classifier()
        evaluation = json.loads((ROOT / 'ml/artifacts/evaluation.json').read_text())
        with (ROOT / evaluation['manifest']).open(encoding='utf-8') as file:
            rows = [r for r in csv.DictReader(file) if r['split'] == 'test']
        scores = np.load(ROOT / 'ml/artifacts/test_predictions.npz')['int8_scores']
        indices = [int(np.argmax(scores.max(axis=1))), int(np.argmin(scores.max(axis=1)))]
        predictions = [classifier.predict(ROOT / rows[i]['image_path']) for i in indices]
        for i, prediction in zip(indices, predictions):
            actual = np.array([prediction['scores'][label] for label in classifier.metadata['labels']])
            checked('live_model_matches_export_' + str(i), np.array_equal(actual, scores[i]))
        high, low = predictions
        threshold = classifier.metadata['score_threshold']
        checked('real_high_and_low_predictions', high['score'] >= threshold and low['score'] < threshold)
        report['predictions'] = [{'image': rows[i]['image_path'], **p} for i, p in zip(indices, predictions)]
        start()
        checked('real_mssql_api', requests.get(BASE + '/health', timeout=5).json()['storage'] == 'mssql')
        checked('unauthorized_read_rejected', requests.get(BASE + f'/api/v1/devices/{device}/status', timeout=5).status_code == 401)
        for category in classifier.metadata['labels']:
            checked('telemetry_' + category, post('telemetry', telemetry(category)).status_code == 200)

        bridge = DecisionBridge(threshold)
        accepted = bridge.process(high)
        checked('accepted_route_before_one_gate_open', accepted['status'] == 'sorted'
                and accepted['target_bin'] == high['category']
                and accepted['trace'].index('POSITION_CHUTE') < accepted['trace'].index('OPEN_GATE')
                and accepted['trace'].count('OPEN_GATE') == 1)
        first = payload(accepted)
        checked('event_created', post('events', first).json()['created'])
        checked('retry_duplicate', post('events', first).json()['duplicate'])
        checked('exactly_one_database_row', sum(e['event_id'] == first['event_id'] for e in events()) == 1)
        changed = {**first, 'score': .81 if first['score'] != .81 else .82}
        checked('same_id_different_payload_rejected', post('events', changed).status_code == 409)
        locked = bridge.process(high)
        checked('entrance_interlock', locked['reason'] == 'input_not_clear' and 'OPEN_GATE' not in locked['trace'])
        checked('interlock_event_stored', post('events', payload(locked)).status_code == 200)

        for name in ('low_score', 'bin_full', 'sensor_invalid', 'camera_timeout'):
            bridge.controller.clear_input()
            bridge.controller.set_bin(high['category'], 95. if name == 'bin_full' else 20., name != 'sensor_invalid')
            if name == 'camera_timeout':
                event = bridge.controller.process(high['category'], high['score'], camera_ok=False)
                event['model_version'] = high['model_version']
            else:
                event = bridge.process(low if name == 'low_score' else high)
            checked('safe_' + name, event['reason'] == name and event['target_bin'] is None and 'OPEN_GATE' not in event['trace'])
            checked('store_' + name, post('events', payload(event)).status_code == 200)

        bridge.controller.clear_input()
        bridge.controller.set_bin(high['category'], 20., True)
        queued = payload(bridge.process(high))
        original = json.dumps(queued, sort_keys=True)
        stop()
        disconnected = False
        try:
            post('events', queued)
        except requests.ConnectionError:
            disconnected = True
        checked('actual_connection_cut', disconnected)
        checked('pending_payload_unchanged', json.dumps(queued, sort_keys=True) == original)
        start()
        checked('restart_preserves_committed_events', any(e['event_id'] == first['event_id'] for e in events()))
        checked('reconnect_sends_pending_event', post('events', queued).json()['created'])
        checked('reconnect_retry_is_duplicate', post('events', queued).json()['duplicate'])

        bridge.controller.clear_input()
        lost = payload(bridge.process(high))
        checked('commit_with_missing_receipt', post('events', lost, fault=True).status_code == 503)
        checked('lost_receipt_retry_deduplicated', post('events', lost).json()['duplicate'])
        stored = events()
        checked('lost_receipt_exactly_one_row', sum(e['event_id'] == lost['event_id'] for e in stored) == 1)
        checked('model_version_and_decision_preserved', all(e['model_version'] == high['model_version'] for e in stored))
        checked('one_row_per_event', len(stored) == 8 and len({e['event_id'] for e in stored}) == 8)

        invalid = telemetry('glass', valid=False)
        checked('invalid_telemetry_received', post('telemetry', invalid).status_code == 200)
        checked('invalid_latest_hides_previous_fill', status()['bins'][0]['fill_pct'] is None and not status()['bins'][0]['sensor_ok'])
        checked('fresh_online', status()['online'])
        print('Waiting 16 seconds for real telemetry expiry...', flush=True)
        time.sleep(16)
        old = status()
        checked('offline_after_silence', not old['online'])
        checked('stale_bins_hide_fill', all(b['stale'] and b['fill_pct'] is None for b in old['bins']))
        for category in classifier.metadata['labels']:
            post('telemetry', telemetry(category, 95. if category == 'paper' else 20., category != 'other')).raise_for_status()
        checked('refresh_after_recovery', status()['online'])
        report['result'] = 'passed'
        report['event_count'] = len(stored)
        report['ui'] = 'pending visual verification'
    except Exception as error:
        report['result'] = 'failed'
        report['error'] = repr(error)
        raise
    finally:
        stop()
        log.close()
        REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--serve')
    args = parser.parse_args()
    serve(args.serve) if args.serve else run()
