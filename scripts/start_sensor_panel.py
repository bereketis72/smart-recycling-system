"""Local live display for sensor_test; this process alone owns the USB port."""
import argparse
from collections import deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import re
import statistics
import threading
import time

import serial
from serial.tools import list_ports
from scripts.bin_level import BinLevel
from scripts.service_identity import identity

ROOT = Path(__file__).resolve().parents[1]
DISTANCE = re.compile(r"SENSOR distance_cm=([0-9.]+) echo_us=([0-9]+) valid=([01])")
BIN_LINE = re.compile(r"BIN ([1-5]) (.+)")


class Monitor:
    def __init__(self):
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.connected = False
        self.port = None
        self.error = "USB bağlantısı bekleniyor."
        self.latest = None
        self.level = BinLevel()
        self.bins = {i: {"level": BinLevel(), "latest": None, "count": 0, "timeouts": 0} for i in range(1, 6)}
        self.multi = False
        self.samples = deque(maxlen=40)
        self.target = 10.0
        self.count = self.timeouts = self.invalid = 0
        self.values = deque(maxlen=20)
        folder = ROOT / "data/sensor_trials"
        folder.mkdir(parents=True, exist_ok=True)
        self.log_path = folder / ("live_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".jsonl")
        self.log = self.log_path.open("a", encoding="utf-8", buffering=1)
        self.worker = threading.Thread(target=self.read_usb, daemon=True)

    def record(self, data):
        self.log.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(), **data}, ensure_ascii=False) + "\n")

    def begin_trial(self, target):
        with self.lock:
            self.target = target
            self.count = self.timeouts = self.invalid = 0
            self.values.clear()
            self.samples.clear()
            self.latest = None
            self.level.reset()
            self.reset_bins()
            self.record({"event": "trial_start", "target_cm": target})

    def receive(self, line):
        bin_match = BIN_LINE.fullmatch(line)
        if bin_match:
            number = int(bin_match[1])
            payload = 'SENSOR ' + bin_match[2]
            match = DISTANCE.fullmatch(payload)
            if match:
                cm = float(match[1])
                status = 'distance' if match[3] == '1' and 2 <= cm <= 400 else 'invalid'
            elif payload == 'SENSOR timeout: no echo':
                cm, status = None, 'timeout'
            else:
                return
            with self.lock:
                self.multi = True
                now = time.monotonic()
                channel = self.bins[number]
                sample = {"cm": cm if status == 'distance' else None, "status": status, "received": now}
                old_warning = channel['level'].warning
                channel['latest'] = sample
                channel['count'] += 1
                channel['timeouts'] += status == 'timeout'
                channel['level'].update(sample['cm'], now)
                level = channel['level'].snapshot(sample['cm'], now)
                if level['warning'] is True and not old_warning:
                    self.record({"event": "bin_warning", "bin": number, **level})
                self.record({"event": "sample", "bin": number, "raw": line, **sample})
            return
        match = DISTANCE.fullmatch(line)
        if match:
            cm = float(match[1])
            good = match[3] == "1" and 2 <= cm <= 400
            status = "distance" if good else "invalid"
        elif line == "SENSOR timeout: no echo":
            cm, status = None, "timeout"
        else:
            return
        with self.lock:
            now = time.monotonic()
            sample = {"status": status, "cm": cm if status == "distance" else None, "received": now}
            self.latest = sample
            old_warning = self.level.warning
            self.level.update(sample["cm"], now)
            level = self.level.snapshot(sample["cm"], now)
            if level["warning"] is True and not old_warning:
                self.record({"event": "bin_warning", "cm": cm, **level})
            self.samples.append(sample)
            self.count += 1
            if status == "distance":
                self.values.append(cm)
            elif status == "timeout":
                self.timeouts += 1
            else:
                self.invalid += 1
            self.record({"event": "sample", "raw": line, "target_cm": self.target, **sample})

    def read_usb(self):
        while not self.stop.is_set():
            try:
                ports = [p for p in list_ports.comports() if p.vid == 0x10C4 and p.pid == 0xEA60]
                if len(ports) != 1:
                    raise RuntimeError("ESP32 USB bağlantısı bekleniyor." if not ports else "Birden fazla ESP32 bağlı; test için yalnız birini bağla.")
                with serial.Serial() as stream:
                    stream.port = ports[0].device
                    stream.baudrate = 115200
                    stream.timeout = .1
                    stream.dtr = False
                    stream.rts = False
                    stream.open()
                    # Purge old buffered output before presenting any reading as live.
                    until = time.monotonic() + 2
                    while time.monotonic() < until and not self.stop.is_set():
                        stream.read(4096)
                    stream.reset_input_buffer()
                    with self.lock:
                        self.port = stream.port
                        self.connected = True
                        self.level.reset()
                        self.reset_bins()
                        self.error = None
                        self.record({"event": "connected", "port": self.port})
                    pending = b""
                    while not self.stop.is_set():
                        block = stream.read(4096)
                        pending += block
                        while b"\n" in pending:
                            line, pending = pending.split(b"\n", 1)
                            self.receive(line.decode("utf-8", errors="replace").strip())
                        if len(pending) > 4096:
                            pending = b""
            except (serial.SerialException, OSError, RuntimeError) as exc:
                with self.lock:
                    self.connected = False
                    self.latest = None
                    self.level.reset()
                    self.reset_bins()
                    self.error = str(exc) if isinstance(exc, RuntimeError) else "USB okunamadı. Bağlantıyı kontrol et; başka seri monitör açıksa kapat."
                self.stop.wait(1.5)

    def reset_bins(self):
        for channel in self.bins.values():
            channel['latest'] = None
            channel['level'].reset()

    def bin_snapshots(self, now):
        result = []
        for number, channel in self.bins.items():
            sample = channel['latest']
            age = now - sample['received'] if sample else None
            live = self.connected and age is not None and age <= 3
            cm = sample['cm'] if live else None
            result.append({"bin": number, "cm": cm,
                           "status": sample['status'] if live else 'unknown',
                           "age_seconds": round(age, 2) if age is not None else None,
                           "count": channel['count'], "timeouts": channel['timeouts'],
                           **channel['level'].snapshot(cm, now)})
        return result

    def snapshot(self):
        with self.lock:
            now = time.monotonic()
            age = now - self.latest["received"] if self.latest else None
            live = self.connected and age is not None and age <= 3
            status = self.latest["status"] if live else ("waiting" if self.connected else "disconnected")
            values = list(self.values)
            return {
                **identity('btu-sensor'), "connected": self.connected, "port": self.port,
                "mode": "multi" if self.multi else "single", "bins": self.bin_snapshots(now),
                "status": status, "cm": self.latest["cm"] if live else None,
                "age_seconds": round(age, 2) if age is not None else None,
                "error": self.error, "target_cm": self.target, "count": self.count,
                "timeouts": self.timeouts, "invalid": self.invalid,
                "recent_valid_count": len(values), "min_cm": min(values) if values else None,
                "max_cm": max(values) if values else None,
                "median_cm": statistics.median(values) if values else None,
                "samples": [{"cm": s["cm"], "status": s["status"], "age_seconds": round(now-s["received"], 2)} for s in self.samples],
                "log_path": str(self.log_path),
                **self.level.snapshot(self.latest["cm"] if live and status == "distance" else None, now),
            }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, code, body, kind="application/json; charset=utf-8"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        if self.path == "/":
            self.send(200, (ROOT / "web/sensor.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path in ("/state", "/health"):
            self.send(200, self.server.monitor.snapshot())
        else:
            self.send(404, {"error": "Adres bulunamadı."})

    def do_POST(self):
        if self.path != "/trial":
            return self.send(404, {"error": "Adres bulunamadı."})
        origin = self.headers.get("Origin")
        if origin and origin != f"http://127.0.0.1:{self.server.server_port}":
            return self.send(403, {"error": "Geçersiz kaynak."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1024:
                raise ValueError()
            body = json.loads(self.rfile.read(size))
            target = body["target_cm"]
            if isinstance(target, bool) or not isinstance(target, (int, float)) or not math.isfinite(target) or not 2 <= target <= 400:
                raise ValueError()
        except (ValueError, TypeError, KeyError, OverflowError):
            return self.send(400, {"error": "Cetvel mesafesini 2–400 cm arasında gir."})
        self.server.monitor.begin_trial(float(target))
        self.send(200, self.server.monitor.snapshot())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8891)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    monitor = Monitor()
    server.monitor = monitor
    monitor.worker.start()
    print(f"BTU Sensor: http://127.0.0.1:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        monitor.stop.set()
        monitor.worker.join(timeout=3)
        server.server_close()
        monitor.log.close()


if __name__ == "__main__":
    main()
