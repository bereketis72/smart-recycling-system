"""BTU Kanal Servosu (GPIO25) — Temiz Kontrol Paneli Sunucusu (Port 8898)."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import sys
import threading
import time
import urllib.error
import urllib.request

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]
PIO_TOOLS = PROJECT_ROOT / "data" / "pio_tools"
if PIO_TOOLS.exists() and str(PIO_TOOLS) not in sys.path:
    sys.path.insert(0, str(PIO_TOOLS))

import serial
import serial.tools.list_ports

SETTINGS_FILE = BASE_DIR / "kanal_ayarlari.json"
DEFAULT_BINS = [20, 55, 85, 115, 145]


class KanalController:
    def __init__(self):
        self.lock = threading.Lock()
        self.ser = None
        self.port_name = "COM8"
        self.connected = False
        self.fw_ready = False
        self.last_error = ""
        self.bins = self._load_bins()
        self.status = {
            "fw": "",
            "pin": 25,
            "armed": False,
            "angle": 90,
            "pulse_us": 0,
            "active_bin": 3,
            "bins": list(self.bins),
            "step_ms": 22,
            "state": "ESP32 USB BAGLANTISI BEKLENIYOR",
        }
        self.logs: list[str] = []

    def _load_bins(self) -> list[int]:
        if SETTINGS_FILE.is_file():
            try:
                data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                bins = data.get("bins")
                if isinstance(bins, list) and len(bins) == 5:
                    return [max(0, min(180, int(x))) for x in bins]
            except Exception:
                pass
        return list(DEFAULT_BINS)

    def _save_bins(self) -> None:
        try:
            SETTINGS_FILE.write_text(
                json.dumps({"port": self.port_name, "pin": 25, "bins": self.bins}, indent=2),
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
                    b = self.bins
                    self.ser.write(f"SETBINS {b[0]} {b[1]} {b[2]} {b[3]} {b[4]}\n".encode("utf-8"))
                    self.ser.flush()
                    self.add_log(f"{self.port_name} bağlandı | Açılar: {self.bins}")
                else:
                    self.last_error = "ESP32 durum yanıtı vermedi."
                    self.add_log(self.last_error)
            except Exception as exc:
                self.disconnect()
                self.last_error = str(exc)
                self.add_log(f"Bağlantı hatası: {exc}")
            return self.get_state()

    def send_command(self, cmd: str, wait_complete: bool = False) -> dict:
        up_cmd = cmd.strip().upper()
        if up_cmd.startswith("SETBINS "):
            parts = cmd.strip().split()
            if len(parts) == 6:
                new_bins = [max(0, min(180, int(x))) for x in parts[1:6]]
                self.bins = list(new_bins)
                self.status["bins"] = list(new_bins)
                self._save_bins()
                self.add_log(f"Kutu açıları kaydedildi: {new_bins}")
        with self.lock:
            if not self.connected or self.ser is None:
                if up_cmd.startswith("SETBINS "):
                    return {
                        "ok": True,
                        "saved_offline": True,
                        "warning": "Açılar kaydedildi; ESP32 bağlanınca karta otomatik gönderilecek.",
                        "status": self.status,
                    }
                return {"ok": False, "error": "ESP32 bağlı değil."}
            try:
                self.add_log(f"Komut: {cmd}")
                self.ser.reset_input_buffer()
                self.ser.write((cmd.strip() + "\n").encode("utf-8"))
                self.ser.flush()

                timeout = 18.0 if wait_complete else 2.5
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
                            if isinstance(data.get("bins"), list) and len(data["bins"]) == 5:
                                self.bins = list(data["bins"])
                            st = data.get("state", "")
                            if not wait_complete:
                                break
                            if any(w in st for w in ("HIZALANDI", "TAMAMLANDI", "DURDURULDU", "KAYDEDILDI")):
                                break
                if cmd.strip().upper().startswith("SETBINS "):
                    self._save_bins()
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
            "status": self.status,
            "logs": self.logs[-15:],
        }


controller = KanalController()


def _proxy_8897(method, path, payload=None):
    url = f"http://127.0.0.1:8897{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read().decode("utf-8"))
        except Exception:
            return None, None
    except Exception:
        return None, None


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
            body = (BASE_DIR / "kanal.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/state":
            st = controller.get_state()
            if not st.get("connected"):
                code, pst = _proxy_8897("GET", "/api/state")
                if code == 200 and isinstance(pst, dict) and pst.get("connected"):
                    self._send_json(pst)
                    return
            self._send_json(st)
        else:
            self._send_json({"error": "Not found"}, 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length)) if length > 0 else {}
        if self.path == "/api/connect":
            res = controller.connect(payload.get("port"))
            if not res.get("connected"):
                code, pres = _proxy_8897("POST", "/api/connect", payload)
                if code == 200 and isinstance(pres, dict):
                    self._send_json(pres)
                    return
            self._send_json(res)
        elif self.path == "/api/command":
            code, pres = _proxy_8897("POST", "/api/command", payload)
            if code is not None and isinstance(pres, dict):
                self._send_json(pres, code)
                return
            res = controller.send_command(
                str(payload.get("cmd", "STATUS")),
                wait_complete=bool(payload.get("wait_complete", False)),
            )
            self._send_json(res, 200 if res.get("ok") else 400)
        else:
            self._send_json({"error": "Not found"}, 404)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8898), Handler)
    print("BTU Kanal Servosu Paneli: http://127.0.0.1:8898", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        controller.disconnect()
        server.server_close()


if __name__ == "__main__":
    main()
