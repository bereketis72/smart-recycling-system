"""Local single-servo calibration control; physical angles require measurement."""
import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Provisional opening correction from the user's ~90-degree observation for
# the old 45-degree button. This is not a measured angle calibration.
LID_US_PER_DEGREE = 1000 / 180
TARGETS = {'left': ('LEFT', 1400), 'center': ('CENTER', 1500), 'right': ('RIGHT', 1600),
           'close': ('CLOSE', 1000), 'open': ('P1250', 1250)}
BIN_TARGETS = {f'bin{i}': (f'B{i}', pulse) for i, pulse in enumerate((1144, 1322, 1500, 1678, 1856), 1)}
TARGETS.update(BIN_TARGETS)
LID_CYCLES = {f'cycle{degree}': (f'P{1000 + round(degree * LID_US_PER_DEGREE)}',
                                1000 + round(degree * LID_US_PER_DEGREE))
              for degree in (10, 20, 30, 40, 45, 90)}
SMALL_LID_CYCLES = {action: LID_CYCLES[action] for action in ('cycle10', 'cycle20', 'cycle40')}
# Legacy firmware capability responses stay unchanged. Web cycles now require
# PULSE_CAPS and send explicit P targets instead of legacy Lxx commands.
LID_STEPS_CAPS = 'BTU_SERVO_STEPS angles=10,20,30,40 close_us=1000 pulses_us=1111,1222,1333,1444'
LID_ANGLES_CAPS = 'BTU_SERVO_LID angles=30,45,90 close_us=1000 pulses_us=1333,1500,2000'
LID_RETURN = ('P1000', 1000)
CALIBRATION_ACTIONS = ('trim_close', 'trim_open', 'save_closed')
DIAGNOSTIC_ACTIONS = {'probe_center': (1500, 0.2), 'probe_upper': (1600, 0.2), 'probe_lower': (1400, 0.2)}
PULSE_CAPS = 'BTU_SERVO_PULSE min_us=500 max_us=2000'
LID_OPEN_WAIT_SECONDS = 1.5
# Longer bounded return trial; same pulse target, not angle calibration.
# Remains below the firmware watchdog (5 s), including serial ACK allowance.
LID_RETURN_WAIT_SECONDS = 3.5



class ServoControl:
    def __init__(self, connection, calibration_path=None):
        self.connection = connection
        self.calibration_path = calibration_path
        self.close_us = 1000
        self.calibrated = False
        self.pulse_targets = False
        self.setup_reset = False
        self.allow_lid10_test = False
        if calibration_path and calibration_path.exists():
            profile = json.loads(calibration_path.read_text(encoding='utf-8'))
            value = profile.get('close_us')
            if type(value) is not int or not 500 <= value <= 1500:
                raise ValueError('Kayıtlı kapalı hedef geçersiz.')
            self.close_us = value
            self.calibrated = True
        self.trim_us = self.close_us
        self.trim_valid = False
        self.lock = threading.Lock()
        self.cancel = threading.Event()
        self.last = 'Henüz hareket komutu gönderilmedi.'
        self.phase = 'idle'
        self.exchange('STATUS', armed=False)

    def exchange(self, command, *, armed, pulse=0, expected=None):
        if expected is None:
            expected = f'BTU_SERVO_TEST pin=26 armed={int(armed)} pulse_us={pulse} timeout_ms=5000'
        # Only passive STATUS and idempotent STOP may be retried. Never replay a
        # movement whose physical outcome is unknown after a lost reply.
        attempts = 2 if command in ('STATUS', 'STOP') else 1
        received = []
        for attempt in range(attempts):
            self.connection.write((command + '\n').encode('ascii'))
            pending = b''
            deadline = time.monotonic() + 1.2
            while time.monotonic() < deadline:
                pending = (pending + self.connection.readline())[-2048:]
                while b'\n' in pending:
                    line, pending = pending.split(b'\n', 1)
                    line = line.decode('utf-8', 'replace').strip()
                    if line:
                        received.append(line)
                    if (expected.fullmatch(line) if hasattr(expected, 'fullmatch') else line == expected):
                        print(f'SERVO_ACK command={command} attempt={attempt + 1}', flush=True)
                        return line
        print(f'SERVO_TIMEOUT command={command} received={received[-3:]!r}', flush=True)
        raise RuntimeError(f'{command} komutunun beklenen yanıtı alınamadı. Bağlantıyı kontrol edip yeniden dene.')

    def reconnect(self):
        import re
        # Replace an invalid Windows handle after USB re-enumeration. Only
        # passive identification and STOP are allowed during recovery.
        self.connection.close()
        self.connection.dtr = False
        self.connection.rts = False
        self.connection.open()
        time.sleep(0.5)
        identity = re.compile(r'BTU_SERVO_TEST pin=26 armed=[01] pulse_us=\d+ timeout_ms=5000')
        self.exchange('STATUS', armed=False, expected=identity)
        self.exchange('STOP', armed=False)
        print('SERVO_RECONNECTED identity_checked=1 PWM_disabled=1', flush=True)

    def ensure_ready(self):
        try:
            self.exchange('STATUS', armed=False)
        except OSError:
            # This failed before ARM or a movement was written. Once the new
            # handle is identified and stopped, the current user request may run.
            self.reconnect()

    def act(self, action):
        if action not in (*TARGETS, *LID_CYCLES, *CALIBRATION_ACTIONS, *DIAGNOSTIC_ACTIONS, 'stop'):
            raise ValueError('Geçersiz hareket.')
        if action == 'stop':
            self.cancel.set()
        if not self.lock.acquire(timeout=2 if action == 'stop' else 0):
            raise RuntimeError('Bir komut sürüyor; kısa süre sonra tekrar dene.')
        try:
            if action == 'stop':
                try:
                    self.exchange('STOP', armed=False)
                except OSError:
                    self.reconnect()
                self.last = 'Kontrol sinyali kapalı. Adaptör beslemesi devam eder.'
                self.phase = 'stopped'
                return self.last
            if action == 'save_closed':
                if not self.pulse_targets or not self.trim_valid:
                    raise ValueError('Önce ince ayar düğmesiyle bir hedef dene ve kapalı olduğunu gözle doğrula.')
                if self.calibration_path:
                    self.calibration_path.parent.mkdir(parents=True, exist_ok=True)
                    temporary = self.calibration_path.with_suffix('.tmp')
                    temporary.write_text(json.dumps({'close_us': self.trim_us}), encoding='utf-8')
                    temporary.replace(self.calibration_path)
                self.close_us = self.trim_us
                self.calibrated = True
                self.last = f'Kapalı hedef {self.close_us} µs olarak kaydedildi; kaydetme hareket göndermez.'
                return self.last
            if action in DIAGNOSTIC_ACTIONS and not self.pulse_targets:
                raise ValueError('Kısa tanılama için kart hedef desteği doğrulanmalı.')
            if action in ('trim_close', 'trim_open'):
                if not self.pulse_targets:
                    raise ValueError('İnce ayar için kart yazılımı güncellenmeli.')
                candidate = self.trim_us + (-25 if action == 'trim_close' else 25)
                if not 500 <= candidate <= 1500:
                    raise ValueError('İnce ayar sınırına ulaşıldı; hareket gönderilmedi.')
            if self.calibrated and action in LID_CYCLES:
                target = self.close_us + LID_CYCLES[action][1] - 1000
                if not 500 <= target <= 2000:
                    raise ValueError('Seçilen açı kayıtlı hedefle komut aralığının dışında; hareket gönderilmedi.')
            self.trim_valid = False
            self.cancel.clear()
            primary_error = None
            try:
                self.ensure_ready()
                if action not in ('close', 'open') and action not in BIN_TARGETS and action not in LID_CYCLES and action not in CALIBRATION_ACTIONS and action not in DIAGNOSTIC_ACTIONS:
                    self.exchange('ARM', armed=True, pulse=1500)
                if not self.cancel.is_set():
                    if action in DIAGNOSTIC_ACTIONS:
                        pulse, duration = DIAGNOSTIC_ACTIONS[action]
                        self.phase = 'probing'
                        self.exchange(f'P{pulse}', armed=True, pulse=pulse)
                        self.cancel.wait(duration)
                    elif action in ('trim_close', 'trim_open'):
                        self.phase = 'adjusting'
                        self.exchange(f'P{candidate}', armed=True, pulse=candidate)
                        self.trim_us = candidate
                        self.cancel.wait(0.35)
                    elif action in LID_CYCLES:
                        # User starts with the lid already closed. Do not issue an
                        # extra initial CLOSE (or ARM/centre) before the opening.
                        command, pulse = LID_CYCLES[action]
                        if self.calibrated:
                            pulse = self.close_us + pulse - 1000
                            command = f'P{pulse}'
                        self.phase = 'opening'
                        self.exchange(command, armed=True, pulse=pulse)
                        self.phase = 'waiting'
                        self.cancel.wait(LID_OPEN_WAIT_SECONDS)
                        if not self.cancel.is_set():
                            self.phase = 'returning'
                            command, pulse = LID_RETURN
                            if self.calibrated:
                                pulse = self.close_us
                                command = f'P{pulse}'
                            self.exchange(command, armed=True, pulse=pulse)
                            self.cancel.wait(LID_RETURN_WAIT_SECONDS)
                    else:
                        command, pulse = TARGETS[action]
                        if self.calibrated and action in ('close', 'open'):
                            pulse = self.close_us + (250 if action == 'open' else 0)
                            command = f'P{pulse}'
                        self.exchange(command, armed=True, pulse=pulse)
                        self.cancel.wait(0.8)
            except Exception as exc:
                self.phase = 'error'
                primary_error = exc
                raise
            finally:
                # Also attempt STOP after a missing/incorrect movement acknowledgement.
                try:
                    self.exchange('STOP', armed=False)
                except Exception as stop_error:
                    self.phase = 'error'
                    if primary_error:
                        raise RuntimeError(f'{primary_error} Ayrıca durdurma onayı da alınamadı.') from primary_error
                    raise stop_error
            self.trim_valid = action in ('trim_close', 'trim_open') and not self.cancel.is_set()
            self.phase = 'stopped' if self.cancel.is_set() else 'complete'
            self.last = ('Çevrim durduruldu; kontrol sinyali kapalı.' if self.cancel.is_set() else
                         'Açılma ve ters yönde başlangıca dönüş komutları onaylandı. Gerçek kapalı konumu gözle kontrol et.' if action in LID_CYCLES else
                         'Kısa komut tamamlandı; kontrol sinyali kapalı. Hareketi gözle kontrol et.')
            if self.trim_valid:
                self.last = f'İnce ayar hedefi {self.trim_us} µs. Kapak tamamen kapandıysa Bu konumu kapalı kaydet düğmesine bas.'
            if action in DIAGNOSTIC_ACTIONS and not self.cancel.is_set():
                self.last = f'Tek kısa {DIAGNOSTIC_ACTIONS[action][0]} µs hedef komutu ve STOP onaylandı; fiziksel hareket ve ses gözlemi bekleniyor.'
            return self.last
        finally:
            self.lock.release()


class Handler(BaseHTTPRequestHandler):
    def respond(self, code, data, content_type='application/json; charset=utf-8'):
        payload = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', content_type)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == '/':
            return self.respond(200, (ROOT / 'web/servo.html').read_bytes(), 'text/html; charset=utf-8')
        if self.path == '/health':
            return self.respond(200, {'service': 'btu-servo', 'project_root': str(ROOT),
                                     'serial_port': self.server.serial_port,
                                     'setup_reset': self.server.control.setup_reset,
                                     'allow_lid10_test': self.server.control.allow_lid10_test,
                                     'lid_presets': self.server.lid_presets,
                                     'lid_cycles': self.server.lid_cycles,
                                     'lid_cycle_version': 3,
                                     'lid_cycle_initial_move': False,
                                     'phase': self.server.control.phase,
                                     'lid_small_steps': self.server.lid_small_steps,
                                     'lid_cycle_degrees': [10, 20, 30, 40, 45, 90] if self.server.lid_small_steps else [30, 45, 90],
                                     'lid_open_wait_seconds': LID_OPEN_WAIT_SECONDS,
                                     'lid_return_wait_seconds': LID_RETURN_WAIT_SECONDS,
                                     'lid_nominal_degrees': 45,
                                     'lid_us_per_degree': LID_US_PER_DEGREE,
                                     'lid_angle_calibrated': False,
                                     'lid_close_us': self.server.control.close_us,
                                     'lid_open_us': self.server.control.close_us + 250,
                                     'lid_calibrated': self.server.control.calibrated,
                                     'lid_trim_us': self.server.control.trim_us,
                                     'lid_trim_valid': self.server.control.trim_valid,
                                     'pulse_targets': self.server.control.pulse_targets,
                                     'bin_presets': self.server.bin_presets,
                                     'last': self.server.control.last})
        self.respond(404, {'error': 'Adres bulunamadı.'})

    def do_POST(self):
        if self.path != '/move':
            return self.respond(404, {'error': 'Adres bulunamadı.'})
        origin = self.headers.get('Origin')
        if origin and origin != f'http://127.0.0.1:{self.server.server_port}':
            return self.respond(403, {'error': 'Geçersiz kaynak.'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 128:
                raise ValueError()
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict) or body.get('action') not in (*TARGETS, *LID_CYCLES, *CALIBRATION_ACTIONS, *DIAGNOSTIC_ACTIONS, 'stop'):
                raise ValueError()
        except (ValueError, TypeError):
            return self.respond(400, {'error': 'Geçersiz hareket.'})
        try:
            if self.server.control.setup_reset and body['action'] not in ('stop', *DIAGNOSTIC_ACTIONS) and not (self.server.control.allow_lid10_test and body['action'] == 'cycle10'):
                return self.respond(409, {'error': 'Ayara baştan başlandı. Hareket düğmeleri kapalı; önce fiziksel başlangıç doğrulanacak.'})
            if (body['action'] in (*CALIBRATION_ACTIONS, *DIAGNOSTIC_ACTIONS, *LID_CYCLES, 'open') or (self.server.control.calibrated and body['action'] in (*LID_CYCLES, 'close', 'open'))) and not self.server.control.pulse_targets:
                return self.respond(409, {'error': 'Kayıtlı kapalı hedef/ince ayar için kart yazılımı güncellenmeli.'})
            if body['action'] in SMALL_LID_CYCLES and not self.server.lid_small_steps:
                return self.respond(409, {'error': '10/20/40 derece hedefleri için kart yazılımı güncellenmeli.'})
            if body['action'] in LID_CYCLES and not self.server.lid_cycles:
                return self.respond(409, {'error': '30/45/90 derece çevrimi için kart yazılımı güncellenmeli.'})
            if body['action'] in ('close', 'open') and not self.server.lid_presets:
                return self.respond(409, {'error': 'Kapak konumlarını destekleyen kart yazılımı henüz yüklenmedi.'})
            if body['action'] in BIN_TARGETS and not self.server.bin_presets:
                return self.respond(409, {'error': 'Beş hedefi destekleyen kart yazılımı henüz yüklenmedi.'})
            self.respond(200, {'message': self.server.control.act(body['action'])})
        except Exception as exc:
            print(f'SERVO_REQUEST_FAILED action={body["action"]} error={exc!r}', flush=True)
            error = exc
            transport_error = False
            while error is not None:
                transport_error = transport_error or isinstance(error, OSError)
                error = error.__cause__
            message = ('USB bağlantısı kesildi. Bağlantı geri geldiğinde düğmeye yeniden bas; '
                       'panel bağlantıyı yenileyecek. Hareket otomatik tekrarlanmadı.'
                       if transport_error else str(exc))
            self.respond(503, {'error': message})


def main():
    import serial
    from serial.tools import list_ports
    parser = argparse.ArgumentParser()
    parser.add_argument('--serial')
    parser.add_argument('--port', type=int, default=8892)
    parser.add_argument('--allow-lid10-test', action='store_true')
    args = parser.parse_args()
    if not args.serial:
        candidates = [p.device for p in list_ports.comports() if p.vid == 0x10C4 and p.pid == 0xEA60]
        if len(candidates) != 1:
            parser.error('Tek kontrol ESP32 bulunamadı; --serial COM... ile doğru portu belirt.')
        args.serial = candidates[0]
    connection = serial.Serial()
    connection.port = args.serial
    connection.baudrate = 115200
    connection.timeout = 0.1
    connection.write_timeout = 1
    connection.dtr = False
    connection.rts = False
    server = None
    try:
        connection.open()
        time.sleep(0.5)
        control = ServoControl(connection, ROOT / 'data/servo-lid-calibration.json')
        # Both trim directions increased opening in the reported mounted test.
        # Keep the fresh setup passive until direction/holding is established.
        control.setup_reset = True
        control.allow_lid10_test = args.allow_lid10_test
        control.last = ('Yalnız yaklaşık 10° aç ve geri dön denemesi etkin; komut henüz gönderilmedi.'
                        if control.allow_lid10_test else
                        'Ayara baştan başlandı. Hareket düğmeleri kapalı; Durdur kullanılabilir.')
        try:
            control.exchange('CAPS', armed=False,
                             expected='BTU_SERVO_CAPS lid_presets=1 close_us=1000 open_us=2000')
            lid_presets = True
        except RuntimeError:
            lid_presets = False
        try:
            control.exchange('BIN_CAPS', armed=False,
                             expected='BTU_SERVO_BINS positions=5 nominal_step_deg=16 pulses_us=1144,1322,1500,1678,1856')
            bin_presets = True
        except RuntimeError:
            bin_presets = False
        try:
            control.exchange('LID_ANGLES', armed=False, expected=LID_ANGLES_CAPS)
            lid_cycles = True
        except RuntimeError:
            lid_cycles = False
        try:
            control.exchange('LID_STEPS', armed=False, expected=LID_STEPS_CAPS)
            lid_small_steps = True
        except RuntimeError:
            lid_small_steps = False
        try:
            control.exchange('PULSE_CAPS', armed=False, expected=PULSE_CAPS)
            control.pulse_targets = True
        except RuntimeError:
            control.pulse_targets = False
        server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
        server.serial_port = args.serial
        server.control = control
        server.lid_presets = lid_presets and bin_presets
        server.bin_presets = bin_presets
        server.lid_cycles = lid_cycles
        server.lid_small_steps = lid_small_steps
        print(f'Servo kontrolü: http://127.0.0.1:{args.port}/', flush=True)
        print('Bu ekran açıkken kontrol kartının USB portunu kullanır. Çıkış: Ctrl+C.', flush=True)
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if server:
            server.server_close()
        if connection.is_open:
            try:
                connection.write(b'STOP\n')
            finally:
                connection.close()


if __name__ == '__main__':
    main()
