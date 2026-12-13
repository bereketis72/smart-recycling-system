"""BTU Kapak Servosu (GPIO26) — Temiz Kontrol Paneli Sunucusu (Port 8897)."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
import threading
import time

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]
PIO_TOOLS = PROJECT_ROOT / "data" / "pio_tools"
if PIO_TOOLS.exists() and str(PIO_TOOLS) not in sys.path:
    sys.path.insert(0, str(PIO_TOOLS))

import serial
import serial.tools.list_ports

SETTINGS_FILE = BASE_DIR / "kapak_ayarlari.json"
DEFAULT_CFG = {
    "port": "COM8",
    "pin": 26,
    "closed_angle": 180,
    "open_angle": 135,
    "closed_angle_2": 180,
    "open_angle_2": 135,
    "hold_ms": 3000,
    "step_ms": 50,
    "hold_close": False,
}


class KapakController:
    def __init__(self):
        self.lock = threading.Lock()
        self.ser = None
        self.cfg = self._load_cfg()
        self.port_name = self.cfg.get("port", "COM8")
        self.connected = False
        self.fw_ready = False
        self.last_error = ""
        self.status = {
            "fw": "",
            "pin": 26,
            "angle": 90,
            "pulse_us": 0,
            "closed_angle": self.cfg["closed_angle"],
            "open_angle": self.cfg["open_angle"],
            "hold_ms": self.cfg["hold_ms"],
            "step_ms": self.cfg["step_ms"],
            "hold_close": self.cfg["hold_close"],
            "state": "ESP32 USB BAGLANTISI BEKLENIYOR",
        }
        self.logs: list[str] = []

    def _load_cfg(self) -> dict:
        data = dict(DEFAULT_CFG)
        if SETTINGS_FILE.is_file():
            try:
                loaded = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    data.update(loaded)
            except Exception:
                pass
        return data

    def _save_cfg(self) -> None:
        try:
            SETTINGS_FILE.write_text(
                json.dumps(self.cfg, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except Exception:
            pass

    def add_log(self, msg: str) -> None:
        ts = time.strftime("%H:%M:%S")
        self.logs.append(f"[{ts}] {msg}")
        if len(self.logs) > 60:
            self.logs = self.logs[-60:]

    def list_ports(self) -> list[dict]:
        return [
            {"device": p.device, "description": p.description}
            for p in serial.tools.list_ports.comports()
        ]

    def disconnect(self) -> None:
        if self.ser is not None:
            try:
                self.ser.close()
            except Exception:
                pass
        self.ser = None
        self.connected = False
        self.fw_ready = False

    def connect(self, port_name: str | None = None) -> dict:
        with self.lock:
            self.disconnect()
            if port_name:
                self.port_name = port_name
                self.cfg["port"] = port_name
            try:
                ser = serial.Serial()
                ser.port = self.port_name
                ser.baudrate = 115200
                ser.timeout = 1.0
                ser.write_timeout = 2.0
                ser.dtr = False
                ser.rts = False
                ser.open()
                self.ser = ser
                self.connected = True
                self.last_error = ""
                time.sleep(0.5)
                self.ser.reset_input_buffer()
                self.ser.write(b"STATUS\n")
                self.ser.flush()
                deadline = time.time() + 2.5
                while time.time() < deadline:
                    raw = self.ser.readline()
                    if not raw:
                        continue
                    line = raw.decode("utf-8", errors="ignore").strip()
                    if line.startswith("{") and line.endswith("}"):
                        data = json.loads(line)
                        if data.get("type") == "status":
                            self.status.update(data)
                            self.fw_ready = True
                            break
                if self.fw_ready:
                    c = self.cfg
                    hc = 1 if c["hold_close"] else 0
                    self.ser.write(
                        f"LIDCONFIG {c['closed_angle']} {c['open_angle']} {c['hold_ms']} {c['step_ms']} {hc}\n".encode("utf-8")
                    )
                    self.ser.flush()
                    time.sleep(0.05)
                    self.ser.write(
                        f"LID2CONFIG {c.get('closed_angle_2', 180)} {c.get('open_angle_2', 135)}\n".encode("utf-8")
                    )
                    self.ser.flush()
                    time.sleep(0.05)
                    self.ser.write(b"SETBINS 30 60 90 120 150\n")
                    self.ser.flush()
                    time.sleep(0.05)
                    self.ser.write(b"SETSTEP 5\n")
                    self.ser.flush()
                    self.add_log(f"{self.port_name} bağlandı | Kapak: {c['closed_angle']}°→{c['open_angle']}°")
                else:
                    self.last_error = "ESP32 durum yanıtı vermedi."
                    self.add_log(self.last_error)
            except Exception as exc:
                self.disconnect()
                self.last_error = str(exc)
                self.add_log(f"Bağlantı hatası: {exc}")
            return self.get_state()

    def send_command(self, cmd: str, wait_complete: bool = False) -> dict:
        with self.lock:
            if not self.connected or self.ser is None:
                self.connect(self.cfg.get("port") or "COM8")
            if not self.connected or self.ser is None:
                return {"ok": False, "error": "ESP32 bağlı değil."}
            try:
                self.add_log(f"Komut: {cmd}")
                self.ser.reset_input_buffer()
                self.ser.write((cmd.strip() + "\n").encode("utf-8"))
                self.ser.flush()

                timeout = 22.0 if wait_complete else 2.5
                deadline = time.time() + timeout
                got = False
                while time.time() < deadline:
                    raw = self.ser.readline()
                    if not raw:
                        if not wait_complete:
                            break
                        continue
                    line = raw.decode("utf-8", errors="ignore").strip()
                    if line.startswith("{") and line.endswith("}"):
                        data = json.loads(line)
                        if data.get("type") == "status":
                            got = True
                            self.status.update(data)
                            st = data.get("state", "")
                            if not wait_complete:
                                break
                            if any(w in st for w in ("TAMAMLANDI", "DURDURULDU", "KAYDEDILDI", "GONDERILDI")):
                                break
                if cmd.strip().upper().startswith("LIDCONFIG "):
                    parts = cmd.strip().split()
                    if len(parts) == 6:
                        self.cfg["closed_angle"] = int(parts[1])
                        self.cfg["open_angle"] = int(parts[2])
                        self.cfg["hold_ms"] = int(parts[3])
                        self.cfg["step_ms"] = int(parts[4])
                        self.cfg["hold_close"] = bool(int(parts[5]))
                        self._save_cfg()
                elif cmd.strip().upper().startswith("LID2CONFIG "):
                    parts = cmd.strip().split()
                    if len(parts) == 3:
                        self.cfg["closed_angle_2"] = int(parts[1])
                        self.cfg["open_angle_2"] = int(parts[2])
                        self._save_cfg()
                if not got:
                    return {"ok": False, "error": "Karttan yanıt alınamadı.", "status": self.status}
                return {"ok": True, "status": self.status}
            except Exception as exc:
                self.last_error = str(exc)
                self.disconnect()
                return {"ok": False, "error": str(exc)}

    def get_state(self) -> dict:
        return {
            "connected": self.connected,
            "fw_ready": self.fw_ready,
            "port": self.port_name,
            "ports": self.list_ports(),
            "last_error": self.last_error,
            "cfg": self.cfg,
            "status": self.status,
            "logs": self.logs[-15:],
        }


controller = KapakController()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _send_json(self, payload: dict, code: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = (BASE_DIR / "kapak.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/state":
            self._send_json(controller.get_state())
        else:
            self._send_json({"error": "Not found"}, 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length)) if length > 0 else {}
        if self.path == "/api/connect":
            self._send_json(controller.connect(payload.get("port")))
        elif self.path == "/api/command":
            raw_cmd = str(payload.get("cmd", "STATUS")).strip()
            upper = raw_cmd.upper()
            if upper == "CYCLE":
                raw_cmd = "LID1CYCLE"
            elif upper == "OPEN":
                raw_cmd = "LIDOPEN"
            elif upper == "CLOSE":
                raw_cmd = "LIDCLOSE"
            elif upper.startswith("CONFIG "):
                raw_cmd = "LIDCONFIG " + raw_cmd[7:]
            res = controller.send_command(
                raw_cmd,
                wait_complete=bool(payload.get("wait_complete", False)),
            )
            self._send_json(res, 200 if res.get("ok") else 400)
        else:
            self._send_json({"error": "Not found"}, 404)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8897), Handler)
    print("BTU Kapak Servosu Paneli: http://127.0.0.1:8897", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        controller.disconnect()
        server.server_close()


if __name__ == "__main__":
    main()
