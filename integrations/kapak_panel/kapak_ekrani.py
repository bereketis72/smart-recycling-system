"""BTU Kapak Servosu (GPIO26) — Temiz Kontrol Paneli Sunucusu (Port 8897)."""
from __future__ import annotations

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
import threading
import time
from urllib.request import Request, urlopen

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
    "closed_angle": 60,
    "open_angle": 110,
    "closed_angle_2": 60,
    "open_angle_2": 110,
    "hold_ms": 3000,
    "step_ms": 5,
    "hold_close": True,
    "bins": [25, 50, 80, 120, 150],
    "chute_step_ms": 5,
}


class KapakController:
    def __init__(self):
        self.lock = threading.Lock()
        self.ser = None
        self.cfg = self._load_cfg()
        self.wifi_ip: str | None = None
        self.wifi_key: str | None = self._load_wifi_key()
        self.port_name = self.cfg.get("port", "COM8")
        self.connected = False
        self.fw_ready = False
        self.last_error = ""
        self.status = {
            "fw": "",
            "pin": 26,
            "angle": 90,
            "pulse_us": 0,
            "active_bin": 3,
            "bins": list(self.cfg.get("bins", [25, 50, 80, 120, 150])),
            "closed_angle": self.cfg["closed_angle"],
            "open_angle": self.cfg["open_angle"],
            "hold_ms": self.cfg["hold_ms"],
            "step_ms": self.cfg["step_ms"],
            "hold_close": self.cfg["hold_close"],
            "state": "ESP32 USB BAGLANTISI BEKLENIYOR",
        }
        self.logs: list[str] = []

    def _load_wifi_key(self) -> str | None:
        prep = PROJECT_ROOT / "data" / "wifi" / "preparation.json"
        if prep.is_file():
            try:
                return json.loads(prep.read_text(encoding="utf-8")).get("test_key")
            except Exception:
                return None
        return None

    def _wifi_request(self, method: str, path: str, payload: dict | None = None, timeout: float = 8.0) -> dict:
        if not self.wifi_ip:
            raise RuntimeError("Wi-Fi IP tanımlı değil.")
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"X-BTU-Key": self.wifi_key or ""}
        if body is not None:
            headers["Content-Type"] = "application/json; charset=utf-8"
        req = Request(f"http://{self.wifi_ip}{path}", data=body, headers=headers, method=method)
        with urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def connect_wifi(self, ip_addr: str) -> dict:
        with self.lock:
            self.disconnect()
            self.wifi_ip = ip_addr.strip()
            if not self.wifi_key:
                self.wifi_key = self._load_wifi_key()
            try:
                data = self._wifi_request("GET", "/state", timeout=5.0)
                if data.get("type") == "status":
                    self.status.update(data)
                self.connected = True
                self.fw_ready = True
                self.port_name = f"Wi-Fi ({self.wifi_ip})"
                self.last_error = ""
                c = self.cfg
                hc = 1 if c["hold_close"] else 0
                bins = c.get("bins") or [25, 50, 80, 120, 150]
                if len(bins) != 5:
                    bins = [25, 50, 80, 120, 150]
                c_step = int(c.get("chute_step_ms", 5))
                for init_cmd in (
                    f"LIDCONFIG {c['closed_angle']} {c['open_angle']} {c['hold_ms']} {c['step_ms']} {hc}",
                    f"LID2CONFIG {c.get('closed_angle_2', 60)} {c.get('open_angle_2', 130)}",
                    f"SETBINS {bins[0]} {bins[1]} {bins[2]} {bins[3]} {bins[4]}",
                    f"SETSTEP {c_step}",
                ):
                    d2 = self._wifi_request("POST", "/command", {"cmd": init_cmd}, timeout=6.0)
                    if d2.get("type") == "status":
                        self.status.update(d2)
                self.status["bins"] = list(bins)
                self.add_log(f"Wi-Fi ({self.wifi_ip}) bağlandı | Kapak: {c['closed_angle']}°→{c['open_angle']}°")
            except Exception as exc:
                self.connected = False
                self.fw_ready = False
                self.last_error = str(exc)
                self.add_log(f"Wi-Fi bağlantı hatası: {exc}")
            return self.get_state()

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
        if port_name and str(port_name).lower().startswith("wifi:"):
            return self.connect_wifi(str(port_name)[5:])
        if self.wifi_ip and (not port_name or str(port_name).startswith("Wi-Fi")):
            return self.connect_wifi(self.wifi_ip)
        with self.lock:
            self.wifi_ip = None
            self.disconnect()
            if port_name:
                self.port_name = port_name
                self.cfg["port"] = port_name
            try:
                ser = serial.Serial(
                    port=self.port_name,
                    baudrate=115200,
                    timeout=0.25,
                    write_timeout=1.5,
                )
                self.ser = ser
                self.connected = True
                self.last_error = ""
                time.sleep(1.2)
                self.ser.reset_input_buffer()
                self.ser.write(b"STATUS\n")
                self.ser.flush()
                deadline = time.time() + 4.5
                retried = False
                while time.time() < deadline:
                    raw = self.ser.readline()
                    if not raw:
                        if not retried:
                            retried = True
                            self.ser.write(b"STATUS\n")
                            self.ser.flush()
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
                    bins = c.get("bins") or [25, 50, 80, 120, 150]
                    if len(bins) != 5:
                        bins = [25, 50, 80, 120, 150]
                    c_step = int(c.get("chute_step_ms", 5))
                    self.ser.write(f"SETBINS {bins[0]} {bins[1]} {bins[2]} {bins[3]} {bins[4]}\n".encode("utf-8"))
                    self.ser.flush()
                    time.sleep(0.05)
                    self.ser.write(f"SETSTEP {c_step}\n".encode("utf-8"))
                    self.ser.flush()
                    t_drain = time.time() + 0.35
                    while time.time() < t_drain:
                        raw2 = self.ser.readline()
                        if not raw2:
                            break
                        line2 = raw2.decode("utf-8", errors="ignore").strip()
                        if line2.startswith("{") and line2.endswith("}"):
                            try:
                                d2 = json.loads(line2)
                                if d2.get("type") == "status":
                                    self.status.update(d2)
                            except Exception:
                                pass
                    self.status["bins"] = list(bins)
                    self.add_log(f"{self.port_name} bağlandı | Kapak: {c['closed_angle']}°→{c['open_angle']}° | Kanal: {bins}")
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
                self.cfg["bins"] = list(new_bins)
                self.status["bins"] = list(new_bins)
                self._save_cfg()
                self.add_log(f"Kutu açıları kaydedildi: {new_bins}")
        elif up_cmd.startswith("SETSTEP "):
            parts = cmd.strip().split()
            if len(parts) == 2:
                self.cfg["chute_step_ms"] = max(1, min(100, int(parts[1])))
                self._save_cfg()

        if self.wifi_ip:
            with self.lock:
                try:
                    c = self.cfg
                    want_bins = c.get("bins") or [25, 50, 80, 120, 150]
                    if up_cmd.startswith("BIN ") and self.status.get("bins") != want_bins and len(want_bins) == 5:
                        b_sync = f"SETBINS {want_bins[0]} {want_bins[1]} {want_bins[2]} {want_bins[3]} {want_bins[4]}"
                        d_bsync = self._wifi_request("POST", "/command", {"cmd": b_sync}, timeout=6.0)
                        if d_bsync.get("type") == "status":
                            self.status.update(d_bsync)
                    if up_cmd in ("LIDCYCLE", "LID1CYCLE", "LID2CYCLE", "LIDOPEN", "LIDCLOSE"):
                        if (
                            self.status.get("lid_closed") != c["closed_angle"]
                            or self.status.get("lid_open") != c["open_angle"]
                            or self.status.get("lid_step_ms") != c["step_ms"]
                            or self.status.get("lid_hold_ms") != c["hold_ms"]
                        ):
                            hc = 1 if c["hold_close"] else 0
                            sync_cmd = f"LIDCONFIG {c['closed_angle']} {c['open_angle']} {c['hold_ms']} {c['step_ms']} {hc}"
                            d_sync = self._wifi_request("POST", "/command", {"cmd": sync_cmd}, timeout=6.0)
                            if d_sync.get("type") == "status":
                                self.status.update(d_sync)
                    self.add_log(f"Wi-Fi Komut: {cmd}")
                    data = self._wifi_request(
                        "POST",
                        "/command",
                        {"cmd": cmd.strip()},
                        timeout=25.0 if wait_complete else 6.0,
                    )
                    if data.get("type") == "status":
                        self.status.update(data)
                    self.connected = True
                    self.fw_ready = True
                    if up_cmd.startswith("LIDCONFIG "):
                        parts = cmd.strip().split()
                        if len(parts) == 6:
                            self.cfg["closed_angle"] = int(parts[1])
                            self.cfg["open_angle"] = int(parts[2])
                            self.cfg["hold_ms"] = int(parts[3])
                            self.cfg["step_ms"] = int(parts[4])
                            self.cfg["hold_close"] = bool(int(parts[5]))
                            self._save_cfg()
                    elif up_cmd.startswith("SETBINS "):
                        self.status["bins"] = list(self.cfg["bins"])
                    return {"ok": True, "status": self.status}
                except Exception as exc:
                    self.last_error = str(exc)
                    self.connected = False
                    if up_cmd.startswith("SETBINS "):
                        self.status["bins"] = list(self.cfg["bins"])
                        return {"ok": True, "saved_offline": True, "warning": f"Açılar kaydedildi; karta gönderilemedi: {exc}", "status": self.status}
                    return {"ok": False, "error": str(exc)}
        with self.lock:
            if not self.connected or self.ser is None:
                self.connect(self.cfg.get("port") or "COM8")
            if not self.connected or self.ser is None:
                if up_cmd.startswith("SETBINS "):
                    self.status["bins"] = list(self.cfg["bins"])
                    return {"ok": True, "saved_offline": True, "warning": "Açılar kaydedildi; ESP32 bağlanınca karta otomatik gönderilecek.", "status": self.status}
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
                            self.fw_ready = True
                            self.status.update(data)
                            st = data.get("state", "")
                            if not wait_complete:
                                break
                            if any(
                                w in st
                                for w in (
                                    "TAMAMLANDI",
                                    "DURDURULDU",
                                    "KAYDEDILDI",
                                    "GONDERILDI",
                                    "HIZALANDI",
                                    "AYARLANDI",
                                    "HAZIR",
                                    "OLCULDU",
                                    "YANKI YOK",
                                )
                            ):
                                break
                up_cmd = cmd.strip().upper()
                if up_cmd.startswith("LIDCONFIG "):
                    parts = cmd.strip().split()
                    if len(parts) == 6:
                        self.cfg["closed_angle"] = int(parts[1])
                        self.cfg["open_angle"] = int(parts[2])
                        self.cfg["hold_ms"] = int(parts[3])
                        self.cfg["step_ms"] = int(parts[4])
                        self.cfg["hold_close"] = bool(int(parts[5]))
                        self._save_cfg()
                elif up_cmd.startswith("SETBINS "):
                    parts = cmd.strip().split()
                    if len(parts) == 6:
                        new_bins = [max(0, min(180, int(x))) for x in parts[1:6]]
                        self.cfg["bins"] = new_bins
                        self.status["bins"] = list(new_bins)
                        self._save_cfg()
                elif up_cmd.startswith("SETSTEP "):
                    parts = cmd.strip().split()
                    if len(parts) == 2:
                        self.cfg["chute_step_ms"] = max(1, min(100, int(parts[1])))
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
            "transport": "wifi" if self.wifi_ip else "usb",
            "wifi_ip": self.wifi_ip,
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
                parts = raw_cmd.split()
                if len(parts) == 5:
                    # Legacy kanal.html speed config: CONFIG <stepMs> <holdPos> 500 2400
                    raw_cmd = f"SETSTEP {parts[1]}"
                else:
                    raw_cmd = "LIDCONFIG " + raw_cmd[7:]
            elif upper.startswith("SAVEBIN "):
                parts = raw_cmd.split()
                if len(parts) == 3:
                    b_idx = int(parts[1]) - 1
                    deg = max(0, min(180, int(parts[2])))
                    bins = list(controller.cfg.get("bins") or [25, 50, 80, 120, 150])
                    if 0 <= b_idx < 5:
                        bins[b_idx] = deg
                        raw_cmd = f"SETBINS {bins[0]} {bins[1]} {bins[2]} {bins[3]} {bins[4]}"
            res = controller.send_command(
                raw_cmd,
                wait_complete=bool(payload.get("wait_complete", False)),
            )
            self._send_json(res, 200 if res.get("ok") else 400)
        else:
            self._send_json({"error": "Not found"}, 404)


def main():
    parser = argparse.ArgumentParser(description="BTU Kapak/Kanal/Sensör Sunucusu (Port 8897)")
    parser.add_argument("--port", type=int, default=8897)
    parser.add_argument("--serial", default=None)
    parser.add_argument("--wifi-ip", default=None, help="Connect to controller ESP32 over Wi-Fi IP instead of USB COM8")
    args = parser.parse_args()
    if args.wifi_ip:
        controller.connect_wifi(args.wifi_ip)
    else:
        controller.connect(args.serial or controller.cfg.get("port") or "COM8")
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"BTU Kapak Servosu Paneli: http://127.0.0.1:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        controller.disconnect()
        server.server_close()


if __name__ == "__main__":
    main()
