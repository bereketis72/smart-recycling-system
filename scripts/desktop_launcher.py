"""Check/start local panels without guessing serial ports or killing services."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen
import webbrowser

from scripts.service_identity import ROOT, identity


def compatible(actual, expected):
    if not isinstance(actual, dict):
        return False
    return all(actual.get(key) == value for key, value in expected.items())


def probe(port, expected):
    try:
        with urlopen(f'http://127.0.0.1:{port}/health', timeout=1) as response:
            actual = json.loads(response.read(65536))
    except (OSError, URLError, ValueError):
        # A listener without our health endpoint is also a conflict, not permission
        # to replace/kill it or silently attach to another application.
        with socket.socket() as connection:
            connection.settimeout(1)
            occupied = connection.connect_ex(('127.0.0.1', port)) == 0
        if occupied:
            raise RuntimeError(f'{port} portunda uyumsuz/yanıt vermeyen hizmet var. Otomatik durdurulmadı.')
        return False
    if not compatible(actual, expected):
        raise RuntimeError(f'{port} portundaki hizmet bu proje/ayarlarla uyuşmuyor. Eski hizmeti kendi terminalinden kapatıp yeniden başlat.')
    return True


def requirements(sensor=False):
    modules = ['serial'] if sensor else ['serial', 'fastapi', 'uvicorn', 'numpy', 'PIL', 'tensorflow']
    errors = [f'Eksik Python paketi: {name}' for name in modules if importlib.util.find_spec(name) is None]
    if not sensor:
        for name in ('mobile/build/web/index.html', 'ml/artifacts/metadata.json', 'ml/artifacts/btu_int8.tflite'):
            if not (ROOT / name).is_file():
                errors.append(f'Eksik dosya: {name}')
    return errors


def camera_port(explicit, ports):
    candidates = [item.device for item in ports]
    if explicit:
        if not re.fullmatch(r'COM[1-9][0-9]*', explicit, re.I):
            raise ValueError('Kamera portunu COM9 gibi belirt.')
        if explicit.upper() not in [name.upper() for name in candidates]:
            raise ValueError(f'{explicit} bağlı aygıt listesinde yok.')
        return explicit.upper()
    matches = [item.device for item in ports if item.vid == 0x1A86]
    if len(matches) != 1:
        raise ValueError('Tek kamera adayı bulunamadı. -CameraPort COM9 ile doğru portu belirt; COM5 varsayılmadı.')
    return matches[0]


def start_service(name, module, port, extra, expected):
    if probe(port, expected):
        print(f'{name} zaten açık: http://127.0.0.1:{port}', flush=True)
        return
    logs = ROOT / 'data/service_logs'
    logs.mkdir(parents=True, exist_ok=True)
    options = {'creationflags': subprocess.CREATE_NO_WINDOW} if os.name == 'nt' else {}
    with (logs / f'{name}.log').open('a', encoding='utf-8') as out, (logs / f'{name}.error.log').open('a', encoding='utf-8') as err:
        process = subprocess.Popen([sys.executable, '-m', module, *extra], cwd=ROOT, stdout=out, stderr=err, **options)
    (logs / f'{name}.pid').write_text(str(process.pid), encoding='ascii')
    for _ in range(30):
        if process.poll() is not None:
            raise RuntimeError(f'{name} açılamadı. Kayıt: data/service_logs/{name}.error.log')
        if probe(port, expected):
            print(f'{name} hazır: http://127.0.0.1:{port}', flush=True)
            return
        time.sleep(0.5)
    raise RuntimeError(f'{name} hazırlık süresi doldu. PID {process.pid}; kaydı incele. Otomatik tekrar açılmadı.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sensor', action='store_true')
    parser.add_argument('--check', action='store_true', help='Yalnız dosya/paket kontrolü; USB, HTTP veya veritabanı açmaz')
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--camera-port', default='')
    args = parser.parse_args()
    errors = requirements(args.sensor)
    print(f'Python: {sys.executable}', flush=True)
    if errors:
        raise RuntimeError('\n'.join(errors) + '\nKurulum: docs/KURULUM.md')
    if args.check:
        print('Dosya/paket kontrolü geçti. USB, model çıkarımı ve hizmet bağlantısı sınanmadı.')
        return
    if args.sensor:
        start_service('sensor_panel', 'scripts.start_sensor_panel', 8891, [], identity('btu-sensor'))
        urls = ['http://127.0.0.1:8891/']
    else:
        from serial.tools.list_ports import comports
        port = camera_port(args.camera_port, list(comports()))
        expected = {**identity('btu-camera'), 'serial_port': port, 'test_mode': False, 'wb_mode': 1, 'lenc': 0}
        # Check both before starting either, so conflicts do not leave half a launch.
        tracking = {**identity('btu-mobile'), 'storage': 'sqlite', 'mode': 'demo'}
        probe(8890, expected)
        probe(8768, tracking)
        start_service('kamera', 'scripts.start_camera_panel', 8890, ['--serial', port], expected)
        start_service('takip', 'scripts.start_mobile', 8768, ['--storage', 'sqlite'], tracking)
        urls = ['http://127.0.0.1:8890/', 'http://127.0.0.1:8768/mobile/']
    if not args.no_browser:
        for url in urls:
            webbrowser.open(url)
    print('Tarayıcıyı kapatmak hizmetleri durdurmaz. USB iletişimi/firmware sağlığı çekim sırasında ayrıca kontrol edilir.')


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, ValueError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
