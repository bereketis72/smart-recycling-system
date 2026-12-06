# -*- coding: utf-8 -*-
"""
ESP32 MG995 Büyük Servo — 5 Kutu Kanal Yönlendirme ve Canlı Açı Kalibrasyon Sitesi
Çalıştırmak için: BUYUK_SERVO_BASLAT.cmd dosyasına çift tıklayın.
Tarayıcıda otomatik olarak http://127.0.0.1:8897 adresini açar.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import webbrowser

# Mevcut bilgisayardaki pyserial ve platformio araçlarını otomatik ekle
BTU_PROJECT_ROOT = Path(os.environ.get("BTU_PROJECT_ROOT", Path(__file__).resolve().parents[2]))
BTU_PIO_TOOLS = BTU_PROJECT_ROOT / "data/pio_tools"
BTU_PIO_CORE = BTU_PROJECT_ROOT / "data/platformio"
if BTU_PIO_TOOLS.exists() and str(BTU_PIO_TOOLS) not in sys.path:
    sys.path.insert(0, str(BTU_PIO_TOOLS))

import serial
from serial.tools import list_ports

BASE_DIR = Path(__file__).resolve().parent
FIRMWARE_DIR = BASE_DIR / "firmware"
SETTINGS_FILE = BASE_DIR / "gorev_ayarlari_v2.json"
HOST = "127.0.0.1"
PORT = 8897

DEFAULT_SETTINGS = {
    "port": "COM8",
    "pin": 25,
    "lid_pin": 26,
    "bins": [58, 74, 90, 106, 122],
    "step_ms": 22,
    "hold_pos": False,
    "min_us": 500,
    "max_us": 2400,
    "lid_closed": 90,
    "lid_open": 90,
    "lid_hold_ms": 3000,
    "lid_step_ms": 20,
    "lid_hold_close": False,
}


class MG995Controller:
    def __init__(self):
        self.lock = threading.RLock()
        self.ser = None
        self.saved = self._load_settings()
        self.port_name = self.saved.get("port", "COM8")
        self.connected = False
        self.fw_ready = False
        self.uploading = False
        self.upload_log = ""
        self.last_error = ""
        self.logs = []
        self.status = {
            "fw": "Bilinmiyor",
            "pin": self.saved["pin"],
            "lid_pin": self.saved["lid_pin"],
            "armed": False,
            "angle": self.saved["bins"][2],
            "pulse_us": 0,
            "active_bin": 3,
            "bins": list(self.saved["bins"]),
            "step_ms": self.saved["step_ms"],
            "hold_pos": self.saved["hold_pos"],
            "min_us": self.saved["min_us"],
            "max_us": self.saved["max_us"],
            "lid_closed": self.saved["lid_closed"],
            "lid_open": self.saved["lid_open"],
            "lid_hold_ms": self.saved["lid_hold_ms"],
            "lid_step_ms": self.saved["lid_step_ms"],
            "lid_hold_close": self.saved["lid_hold_close"],
            "state": "ESP32 USB BAGLANTISI ARANIYOR...",
        }
        # Başlangıçta siteyi asla kilitlememek için bağlantı arka planda yapılır!

    def _load_settings(self):
        data = dict(DEFAULT_SETTINGS)
        if SETTINGS_FILE.is_file():
            try:
                loaded = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    data.update(loaded)
                    if not isinstance(data.get("bins"), list) or len(data["bins"]) != 5:
                        data["bins"] = list(DEFAULT_SETTINGS["bins"])
            except Exception:
                pass
        return data

    def save_settings_disk(self):
        self.saved.update({
            "port": self.port_name,
            "pin": int(self.status.get("pin", 25)),
            "lid_pin": int(self.status.get("lid_pin", 26)),
            "bins": [int(x) for x in self.status.get("bins", [58, 74, 90, 106, 122])],
            "step_ms": int(self.status.get("step_ms", 22)),
            "hold_pos": bool(self.status.get("hold_pos", False)),
            "min_us": int(self.status.get("min_us", 500)),
            "max_us": int(self.status.get("max_us", 2400)),
            "lid_closed": int(self.status.get("lid_closed", 90)),
            "lid_open": int(self.status.get("lid_open", 90)),
            "lid_hold_ms": int(self.status.get("lid_hold_ms", 3000)),
            "lid_step_ms": int(self.status.get("lid_step_ms", 20)),
            "lid_hold_close": bool(self.status.get("lid_hold_close", False)),
        })
        try:
            SETTINGS_FILE.write_text(json.dumps(self.saved, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception as e:
            self.add_log(f"Ayar dosyası kaydedilemedi: {e}")

    def add_log(self, msg):
        ts = time.strftime("%H:%M:%S")
        self.logs.append(f"[{ts}] {msg}")
        if len(self.logs) > 90:
            self.logs = self.logs[-90:]

    def _is_usb_serial(self, p):
        desc = (p.description or "").lower()
        if "bluetooth" in desc:
            return False
        if p.vid is not None:
            return True
        return any(k in desc for k in ("cp210", "ch340", "usb", "uart", "silicon labs", "ftdi"))

    def available_ports(self):
        out = []
        for p in list_ports.comports():
            if "bluetooth" in (p.description or "").lower():
                continue
            out.append({"device": p.device, "description": p.description})
        return out

    def find_esp_port(self):
        usb_ports = [p.device for p in list_ports.comports() if self._is_usb_serial(p)]
        if not usb_ports:
            return None
        if self.port_name in usb_ports:
            return self.port_name
        if "COM8" in usb_ports:
            return "COM8"
        return usb_ports[0]

    def disconnect(self):
        if self.ser is not None:
            try:
                self.ser.close()
            except Exception:
                pass
        self.ser = None
        self.connected = False
        self.fw_ready = False

    def connect(self, port_name=None):
        with self.lock:
            if port_name:
                self.port_name = port_name
            self.disconnect()

            # Bluetooth portlarına bağlanıp donmasını engelle
            all_ports = {p.device: p for p in list_ports.comports()}
            if self.port_name not in all_ports:
                self.connected = False
                self.fw_ready = False
                self.status["state"] = "ESP32 USB KABLOSUNU TAKIN (COM8 BEKLENIYOR)"
                return
            if "bluetooth" in (all_ports[self.port_name].description or "").lower():
                self.connected = False
                self.fw_ready = False
                self.status["state"] = "BLUETOOTH PORTU ATLANDI - ESP32 USB TAKIN"
                return

            try:
                ser = serial.Serial()
                ser.port = self.port_name
                ser.baudrate = 115200
                ser.timeout = 0.6
                ser.write_timeout = 0.8
                ser.dtr = False
                ser.rts = False
                ser.open()
                self.ser = ser
                time.sleep(0.25)
                self.ser.reset_input_buffer()
                self.connected = True
                self.last_error = ""
                self.add_log(f"{self.port_name} portuna bağlanıldı.")
                self._query_status_locked()
                if self.fw_ready:
                    self._sync_saved_to_esp_locked()
            except Exception as e:
                self.connected = False
                self.fw_ready = False
                self.last_error = f"{self.port_name} açılamadı (Küçük servo ekranı açıksa onu kapatın): {e}"
                self.status["state"] = "PORT ACILAMADI (DIGER EKRAN ACIK OLABILIR)"
                self.add_log(self.last_error)

    def _sync_saved_to_esp_locked(self):
        """Diskte kayıtlı kutu açılarını ve pin ayarlarını ESP32'ye yükler."""
        s = self.saved
        b = s["bins"]
        cmds = [
            f"PINS {s['pin']} {s['lid_pin']}",
            f"SETBINS {b[0]} {b[1]} {b[2]} {b[3]} {b[4]}",
            f"CONFIG {s['step_ms']} {1 if s['hold_pos'] else 0} {s['min_us']} {s['max_us']} {s['lid_closed']} {s['lid_open']} {s['lid_hold_ms']}",
        ]
        cmds.append(f"LIDCONFIG {s['lid_closed']} {s['lid_open']} {s['lid_hold_ms']} {s['lid_step_ms']} {int(s['lid_hold_close'])}")
        for c in cmds:
            try:
                self.ser.write((c + "\n").encode("utf-8"))
                self.ser.flush()
                time.sleep(0.08)
                while self.ser.in_waiting:
                    raw = self.ser.readline().decode("utf-8", errors="ignore").strip()
                    if raw.startswith("{") and raw.endswith("}"):
                        data = json.loads(raw)
                        if data.get("type") == "status":
                            self.status.update(data)
            except Exception:
                break
        self.add_log(f"Kayıtlı 5 kutu açıları ESP32'ye aktarıldı: {b}")

    def _query_status_locked(self):
        self.fw_ready = False
        if not self.connected or not self.ser:
            return
        try:
            self.ser.reset_input_buffer()
            self.ser.write(b"STATUS\n")
            self.ser.flush()
            deadline = time.time() + 1.3
            while time.time() < deadline:
                raw = self.ser.readline()
                if not raw:
                    continue
                line = raw.decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                if "BTU_IDLE_RESET" in line or "BTU_SERVO_TEST" in line:
                    self.fw_ready = False
                    self.status["fw"] = line.split()[0]
                    self.status["state"] = "ESP32'YE BUYUK SERVO KODU YUKLENMELI"
                    self.add_log("ESP32 üzerinde eski/farklı yazılım algılandı. 'ESP32'ye Kodu Yükle' butonuna basın.")
                    return
                if line.startswith("{") and line.endswith("}"):
                    data = json.loads(line)
                    if data.get("type") == "status":
                        fw = data.get("fw", "")
                        if fw == "BTU_SERVO_ROLES_V4":
                            self.status.update(data)
                            self.fw_ready = True
                        else:
                            self.fw_ready = False
                            self.status["fw"] = fw
                            self.status["state"] = "ESP32'DE KUCUK SERVO KODU VAR -> BUYUK SERVO KODUNU YUKLEYIN"
                            self.add_log(f"ESP32'de farklı yazılım ({fw}) var. Büyük servo yazılımını yükleyin.")
                        return
            self.last_error = "ESP32 durum sorgusuna yeni yanıt vermedi. USB açık olması firmware hazır demek değildir."
            self.status["state"] = "KARTTAN YANIT ALINAMADI"
            self.add_log(self.last_error)
        except Exception as e:
            self.status["state"] = "SERI HABERLESME HATASI"
            self.last_error = f"Seri haberleşme hatası: {e}"
            self.add_log(self.last_error)

    def send_command(self, cmd, wait_complete=False):
        if cmd.strip().upper() == "STOP" and self.connected and self.ser and not self.uploading:
            # Kilidi beklemeden acil STOP gönder
            try:
                self.ser.write(b"STOP\n")
                self.ser.flush()
            except Exception:
                pass

        with self.lock:
            if self.uploading:
                return {"ok": False, "error": "Şu an ESP32'ye yazılım yükleniyor, lütfen bekleyin."}
            if not self.connected or not self.ser:
                self.connect(self.port_name)
                if not self.connected:
                    return {"ok": False, "error": self.last_error or "ESP32 bağlı değil."}

            if not self.fw_ready and cmd.strip().upper() not in ("STATUS", "STOP"):
                return {"ok": False, "error": "Yeni görev firmware yüklenmeli; eski yazılıma hareket gönderilmedi."}

            try:
                self.add_log(f"Komut: {cmd}")
                self.ser.reset_input_buffer()
                self.ser.write((cmd.strip() + "\n").encode("utf-8"))
                self.ser.flush()

                received_status = False
                timeout = 35.0 if wait_complete else 2.5
                deadline = time.time() + timeout
                cmd_upper = cmd.strip().upper()
                while time.time() < deadline:
                    raw = self.ser.readline()
                    if not raw:
                        if not wait_complete:
                            break
                        continue
                    line = raw.decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue
                    if line.startswith("{") and line.endswith("}"):
                        data = json.loads(line)
                        if data.get("type") == "status":
                            if data.get("fw") != "BTU_SERVO_ROLES_V4":
                                self.fw_ready = False
                                return {
                                    "ok": False,
                                    "error": "ESP32 içinde henüz Büyük Servo (MG995) kodu yüklü değil! Yukarıdaki mor 'ESP32'ye Büyük Servo Kodunu Yükle' butonuna tıklayın.",
                                }
                            received_status = True
                            self.status.update(data)
                            self.fw_ready = True
                            st = data.get("state", "")
                            self.add_log(f"{st} | Açı: {data.get('angle')}° | PWM: {data.get('pulse_us')} µs")

                            if any(k in cmd for k in ("SAVEBIN", "SETBINS", "CONFIG", "PINS")):
                                self.save_settings_disk()

                            if not wait_complete:
                                break

                            if cmd_upper.startswith("BIN "):
                                if "HIZALANDI" in st or "DURDURULDU" in st:
                                    break
                                continue
                            if cmd_upper == "LIDCYCLE":
                                if any(w in st for w in ("KAPAK CEVRIMI TAMAMLANDI", "DURDURULDU", "ONCE ")):
                                    break
                                continue
                            if cmd_upper.startswith("SORT "):
                                if any(w in st for w in ("ISLEM TAMAMLANDI", "DURDURULDU", "ONCE ")):
                                    break
                                continue

                            busy_words = ("YONLENIYOR", "GIDILIYOR", "ACILIYOR", "BEKLENIYOR", "KAPATILIYOR", "TUTULUYOR")
                            if not any(w in st for w in busy_words):
                                break
                if not received_status:
                    self.fw_ready = False
                    self.last_error = "Komuta yeni kart yanıtı alınamadı; eski durum başarı sayılmadı."
                    self.status["state"] = "KARTTAN YANIT ALINAMADI"
                    self.add_log(self.last_error)
                    return {"ok": False, "error": self.last_error, "status": self.status}
                return {"ok": True, "status": self.status}
            except Exception as e:
                self.last_error = str(e)
                self.add_log(f"Hata: {e}")
                self.disconnect()
                return {"ok": False, "error": str(e)}

    def _finish_upload(self, target_port, upload_error):
        self.connect(target_port)
        if upload_error:
            self.last_error = upload_error
            self.status["state"] = "YUKLEME BASARISIZ - " + ("KART YANITI VAR" if self.fw_ready else "KART YANITI YOK")
        elif not self.fw_ready:
            self.status["state"] = "YUKLEME BITTI - KART YANITI DOGRULANMADI"

    def upload_firmware(self):
        if self.uploading:
            return {"ok": False, "error": "Yükleme zaten devam ediyor."}

        def _worker():
            with self.lock:
                self.uploading = True
                self.upload_log = "MG995 Büyük Servo yazılımı derleniyor ve ESP32'ye yükleniyor...\n"
                self.status["state"] = "ESP32'YE YAZILIM YUKLENIYOR..."
                target_port = self.port_name
                self.disconnect()

            # Türkçe karakter ('büyük servo') kaynaklı derleyici hatasını önlemek için ASCII temp klasöründe derle
            build_root = Path(tempfile.gettempdir()) / "btu_mg995_firmware_build"
            upload_error = ""
            try:
                if build_root.exists():
                    shutil.rmtree(build_root, ignore_errors=True)
                shutil.copytree(FIRMWARE_DIR, build_root)

                env = os.environ.copy()
                if BTU_PIO_TOOLS.exists():
                    existing = env.get("PYTHONPATH", "")
                    env["PYTHONPATH"] = str(BTU_PIO_TOOLS) + (os.pathsep + existing if existing else "")
                if BTU_PIO_CORE.exists():
                    env["PLATFORMIO_CORE_DIR"] = str(BTU_PIO_CORE)

                cmd = [
                    sys.executable, "-m", "platformio", "run",
                    "--project-dir", str(build_root),
                    "-e", "esp32_mg995",
                    "-t", "upload",
                    "--upload-port", target_port,
                ]
                self.add_log(f"PlatformIO yüklemesi başlatıldı ({target_port})...")
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env=env,
                )
                lines = []
                for line in proc.stdout:
                    lines.append(line)
                    self.upload_log = "".join(lines[-38:])
                proc.wait()
                if proc.returncode == 0:
                    self.add_log("ESP32 Büyük Servo yazılım yüklemesi BAŞARILI!")
                    self.upload_log += "\n✅ YÜKLEME BAŞARILI! Kayıtlı kutu açıları aktarılıyor..."
                else:
                    upload_error = f"Yazılım yüklemesi başarısız (Kod: {proc.returncode}). Yükleme günlüğünü kontrol edin."
                    self.add_log(f"Yükleme hatası (Kod: {proc.returncode})")
                    self.upload_log += f"\n❌ YÜKLEME BAŞARISIZ (Kod: {proc.returncode})"
            except Exception as e:
                upload_error = f"Yazılım yükleme hatası: {e}"
                self.upload_log += f"\n❌ Hata: {e}"
                self.add_log(f"Yükleme hatası: {e}")
            finally:
                time.sleep(1.0)
                self.uploading = False
                self._finish_upload(target_port, upload_error)

        threading.Thread(target=_worker, daemon=True).start()
        return {"ok": True}


controller = MG995Controller()

HTML_PAGE = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MG995 Büyük Servo — Kapak Kontrolü</title>
<style>
  :root {
    --bg: #0b1120;
    --card: #172033;
    --card2: #0f172a;
    --border: #2dd4bf33;
    --line: #334155;
    --text: #f8fafc;
    --muted: #94a3b8;
    --green: #22c55e;
    --blue: #3b82f6;
    --cyan: #06b6d4;
    --amber: #f59e0b;
    --red: #ef4444;
    --purple: #a855f7;
  }
  * { box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }
  body { margin: 0; padding: 18px; background: var(--bg); color: var(--text); }
  .container { max-width: 1140px; margin: 0 auto; }
  h1 { margin: 0 0 4px 0; font-size: 24px; display: flex; align-items: center; gap: 10px; }
  .subtitle { color: var(--muted); font-size: 13.5px; margin-bottom: 14px; }
  .grid-2 { display: grid; grid-template-columns: 1.08fr 0.92fr; gap: 16px; }
  @media (max-width: 880px) { .grid-2 { grid-template-columns: 1fr; } }
  .card {
    background: var(--card); border: 1px solid var(--line);
    border-radius: 14px; padding: 16px; margin-bottom: 16px;
  }
  .card h2 {
    margin: 0 0 12px 0; font-size: 16.5px; color: #e2e8f0;
    border-bottom: 1px solid var(--line); padding-bottom: 8px;
    display: flex; justify-content: space-between; align-items: center;
  }
  .status-banner {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
    gap: 12px; padding: 12px 16px; border-radius: 12px;
    background: var(--card2); border: 1px solid var(--line); margin-bottom: 14px;
  }
  .badge { padding: 6px 12px; border-radius: 999px; font-weight: 700; font-size: 12.5px; }
  .badge-ok { background: rgba(34,197,94,0.18); color: #4ade80; border: 1px solid #22c55e; }
  .badge-warn { background: rgba(245,158,11,0.18); color: #fbbf24; border: 1px solid #f59e0b; }
  .badge-err { background: rgba(239,68,68,0.18); color: #f87171; border: 1px solid #ef4444; }
  .metrics { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin-bottom: 16px; }
  @media (max-width: 720px) { .metrics { grid-template-columns: repeat(2, 1fr); } }
  .metric { background: var(--card2); padding: 10px; border-radius: 10px; text-align: center; border: 1px solid var(--line); }
  .metric .label { font-size: 11.5px; color: var(--muted); }
  .metric .val { font-size: 18px; font-weight: 800; color: #38bdf8; margin-top: 2px; }
  .btn {
    cursor: pointer; border: none; border-radius: 10px;
    padding: 12px 14px; font-size: 14px; font-weight: 700;
    color: white; transition: all 0.14s; display: inline-flex;
    align-items: center; justify-content: center; gap: 6px;
  }
  .btn:hover { filter: brightness(1.1); transform: translateY(-1px); }
  .btn:active { transform: translateY(0); }
  .btn-bin {
    background: #1e293b; border: 2px solid #3b82f6; flex-direction: column;
    padding: 12px 8px; flex: 1; min-width: 90px;
  }
  .btn-bin.active { background: linear-gradient(135deg, #15803d, #22c55e); border-color: #86efac; }
  .btn-bin span.deg { font-size: 12px; color: #cbd5e1; font-weight: 600; }
  .btn-sweep { background: linear-gradient(135deg, #0284c7, #06b6d4); width: 100%; padding: 14px; font-size: 15px; }
  .btn-stop { background: var(--red); width: 100%; padding: 13px; font-size: 15px; }
  .btn-upload { background: linear-gradient(135deg, #7e22ce, #a855f7); }
  .btn-save-bin { background: #0f766e; border: 1px solid #14b8a6; font-size: 12.5px; padding: 9px 8px; flex: 1; min-width: 95px; }
  .btn-nudge { background: #334155; padding: 9px 12px; font-size: 13.5px; }
  .btn-sm { padding: 7px 12px; font-size: 12.5px; }
  .row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  select, input[type=number] {
    background: #090d16; color: white; border: 1px solid var(--line);
    padding: 7px 10px; border-radius: 8px; font-size: 13.5px;
  }
  input[type=range] { width: 100%; accent-color: #38bdf8; cursor: pointer; }
  .bin-inputs { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; margin-top: 10px; }
  .bin-input-box {
    background: var(--card2); border: 1px solid var(--line); border-radius: 8px;
    padding: 8px; text-align: center;
  }
  .bin-input-box label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 4px; font-weight: 700; }
  .bin-input-box input { width: 100%; text-align: center; font-weight: 700; }
  .alert-box {
    background: rgba(168, 85, 247, 0.16); border: 2px solid #a855f7;
    border-radius: 12px; padding: 14px; margin-bottom: 14px; display: none;
  }
  .log-box {
    background: #070b12; border: 1px solid var(--line); border-radius: 8px;
    padding: 10px; font-family: Consolas, monospace; font-size: 12px;
    height: 150px; overflow-y: auto; color: #93c5fd; white-space: pre-wrap;
  }
  canvas#radarCanvas {
    width: 100%; height: 245px; background: #090f1d;
    border-radius: 10px; border: 1px solid var(--line); display: block;
    margin-bottom: 12px; cursor: pointer;
  }
</style>
</head>
<body>
<div class="container">
  <h1>⚙️ MG995 Büyük Servo — Kapak Kontrolü</h1>
  <div class="subtitle">Büyük MG995: kapak GPIO26 • Küçük SG90: kanal GPIO25</div>

  <!-- Firmware Uyarısı -->
  <div id="fwAlert" class="alert-box">
    <div style="font-weight:700; color:#e9d5ff; margin-bottom:6px;">
      ⚡ Yeni görev yazılımı gerekli: SG90 kanal P25, MG995 kapak P26.
    </div>
    <div style="font-size:13px; color:#cbd5e1; margin-bottom:10px;">
      Aşağıdaki butona tıklayın; 20-30 saniye içinde büyük servo kontrol yazılımı ESP32'ye otomatik yüklenecektir. (Not: Küçük servo penceresi açıksa COM8 çakışmaması için önce onu kapatın.)
    </div>
    <button class="btn btn-upload" style="width:100%;" onclick="uploadFirmware()">⚡ 1. Adım: ESP32'ye Büyük Servo Kodunu Şimdi Yükle</button>
  </div>

  <!-- Üst Durum Çubuğu -->
  <div class="status-banner">
    <div>
      <div style="font-size:11.5px; color:var(--muted);">SİSTEM DURUMU</div>
      <div id="stateText" style="font-size:17px; font-weight:800; color:#4ade80;">BAĞLANTI KONTROL EDİLİYOR...</div>
    </div>
    <div class="row">
      <span id="connBadge" class="badge badge-warn">Kontrol Ediliyor</span>
      <select id="portSelect"></select>
      <button class="btn btn-sm btn-nudge" onclick="changePort()">Bağlan / Yenile</button>
      <button class="btn btn-sm btn-upload" onclick="uploadFirmware()">⚡ ESP32'ye Kodu Yükle</button>
    </div>
  </div>

  <div class="card"><h2>BÜYÜK SERVO MG995 — KAPAK AÇ / KAPAT</h2>
  <p>MG995 kapak P26 • SG90 kanal P25. Eski SG90 kapak 126°/55° kaydı arşivde korunur. Buradaki 90°/90° başlangıcı kalibrasyon değildir; kutu açıları da taslaktır.</p>
  <label>Kapalı hedef <input id="lidClosedNew" type="number" min="0" max="180" value="90"></label>
  <label>Açık hedef <input id="lidOpenNew" type="number" min="0" max="180" value="90"></label>
  <button class="btn btn-bin" onclick="saveMotorConfig()">Kapak ayarlarını kaydet</button>
  <button class="btn btn-bin" onclick="sendCmd('LIDOPEN',true)">MG995 kapağı aç</button>
  <button class="btn btn-bin" onclick="sendCmd('LIDCLOSE',true)">MG995 kapağı kapat</button>
  <button class="btn btn-stop" onclick="sendCmd('STOP',false)">DURDUR</button>
  <p>Açık ve kapalı hedefler farklı seçildikten sonra tam senaryo kullanılabilir. Gösterilen açılar komut hedefidir; fiziksel ölçüm değildir.</p></div>

  <h2>KÜÇÜK SERVO SG90 — KANAL YÖNLENDİRME</h2>
  <!-- Üst Metrikler -->
  <div class="metrics">
    <div class="metric"><div class="label">Anlık Kanal Açısı</div><div class="val" id="mAngle">90°</div></div>
    <div class="metric"><div class="label">Seçili Hedef</div><div class="val" id="mBin">Kutu 3</div></div>
    <div class="metric"><div class="label">PWM Darbesi</div><div class="val" id="mPulse">0 µs</div></div>
    <div class="metric"><div class="label">SG90 Kanal Sinyal Pini</div><div class="val" id="mPin">GPIO 25</div></div>
    <div class="metric"><div class="label">Kayıtlı Açılar (1..5)</div><div class="val" id="mBins" style="font-size:14px;">58·74·90·106·122°</div></div>
  </div>

  <div class="grid-2">
    <!-- SOL SÜTUN: Canlı Harita + 5 Kutu Butonları -->
    <div>
      <div class="card">
        <h2>
          <span>📡 Canlı Kanal ve 5 Kutu Haritası</span>
          <span style="font-size:12px; color:var(--muted); font-weight:400;">Kutuların üzerine tıklayarak da yönlendirebilirsiniz</span>
        </h2>

        <canvas id="radarCanvas" height="245"></canvas>

        <div style="font-size:13px; color:var(--muted); margin-bottom:8px; font-weight:600;">
          🎯 Tek Tıkla Kutuya Yönlendir (Yumuşak Kalkış & Duruş):
        </div>
        <div class="row" style="margin-bottom:12px;">
          <button class="btn btn-bin" id="btnBin1" onclick="goBin(1)"><b>KUTU 1</b><span class="deg" id="degBin1">58°</span></button>
          <button class="btn btn-bin" id="btnBin2" onclick="goBin(2)"><b>KUTU 2</b><span class="deg" id="degBin2">74°</span></button>
          <button class="btn btn-bin active" id="btnBin3" onclick="goBin(3)"><b>KUTU 3 (Merkez)</b><span class="deg" id="degBin3">90°</span></button>
          <button class="btn btn-bin" id="btnBin4" onclick="goBin(4)"><b>KUTU 4</b><span class="deg" id="degBin4">106°</span></button>
          <button class="btn btn-bin" id="btnBin5" onclick="goBin(5)"><b>KUTU 5</b><span class="deg" id="degBin5">122°</span></button>
        </div>

        <div class="row" style="margin-bottom:10px;">
          <button class="btn btn-sweep" onclick="sendCmd('SWEEP', true)">
            🔄 5 Kutuyu Sırayla Gez (1 → 2 → 3 → 4 → 5 → Merkez Testi)
          </button>
        </div>

        <button class="btn btn-stop" onclick="sendCmd('STOP', false)">
          🛑 ACİL DURDUR (Sinyali Anında Kes / Motoru Serbest Bırak)
        </button>
      </div>

      <!-- İKİLİ SİSTEM TESTİ (SG90 Kanal + MG995 Kapak Birlikte) -->
      <div class="card">
        <h2>
          <span>🤝 Tam Senaryo Testi (SG90 Kanal + MG995 Kapak Birlikte)</span>
        </h2>
        <p style="font-size:12.5px; color:var(--muted); margin-top:0;">
          İki motoru aynı anda ESP32'ye bağladığınızda (Örn: SG90 kanal = <b>P25</b>, MG995 kapak = <b>P26</b>): Önce kanal seçilen kutuya döner, durunca kapak açılır, <b>3 sn</b> bekler ve kapak kapanır!
        </p>
        <div class="row">
          <button class="btn btn-sm" style="background:#2563eb; flex:1;" onclick="sendCmd('SORT 1', true)">🚀 Kutu 1'e At</button>
          <button class="btn btn-sm" style="background:#2563eb; flex:1;" onclick="sendCmd('SORT 2', true)">🚀 Kutu 2'ye At</button>
          <button class="btn btn-sm" style="background:#2563eb; flex:1;" onclick="sendCmd('SORT 3', true)">🚀 Kutu 3'e At</button>
          <button class="btn btn-sm" style="background:#2563eb; flex:1;" onclick="sendCmd('SORT 4', true)">🚀 Kutu 4'e At</button>
          <button class="btn btn-sm" style="background:#2563eb; flex:1;" onclick="sendCmd('SORT 5', true)">🚀 Kutu 5'e At</button>
        </div>
      </div>
    </div>

    <!-- SAĞ SÜTUN: Canlı Açı Arama ve Öğretme (Kalibrasyon) -->
    <div>
      <div class="card">
        <h2>🎯 Canlı Açı Bulma & Kutulara Öğretme (Kalibrasyon)</h2>
        <p style="font-size:12.5px; color:var(--muted); margin-top:0;">
          <b>Nasıl Yapılır?</b> Kaydırıcı veya <b>-1° / +1°</b> butonlarıyla kanalı gözünüzle tam kutunun ağzına hizalayın, ardından <b>"Şu Anki Açıyı Kutu X'e Kaydet"</b> butonuna basın!
        </p>

        <div style="background:var(--card2); padding:12px; border-radius:10px; border:1px solid var(--line); margin-bottom:12px;">
          <div style="display:flex; justify-content:space-between; margin-bottom:6px; font-size:14px;">
            <span>🔍 Canlı Deneme Açısı:</span>
            <b id="lblSliderAngle" style="color:#38bdf8; font-size:17px;">90°</b>
          </div>
          <input type="range" id="testSlider" min="0" max="180" value="90"
            oninput="document.getElementById('lblSliderAngle').innerText=this.value+'°'"
            onchange="gotoSliderAngle()">

          <div class="row" style="justify-content:center; margin-top:10px;">
            <button class="btn btn-nudge" onclick="nudge(-5)">⏪ -5°</button>
            <button class="btn btn-nudge" onclick="nudge(-2)">◀ -2°</button>
            <button class="btn btn-nudge" onclick="nudge(-1)">◁ -1°</button>
            <button class="btn btn-nudge" style="background:#0284c7;" onclick="setExactAngle(90)">🎯 90° (Tam Merkez)</button>
            <button class="btn btn-nudge" onclick="nudge(1)">+1° ▷</button>
            <button class="btn btn-nudge" onclick="nudge(2)">+2° ▶</button>
            <button class="btn btn-nudge" onclick="nudge(5)">+5° ⏩</button>
          </div>
        </div>

        <div style="font-size:12.5px; color:#cbd5e1; margin-bottom:6px; font-weight:700;">
          📌 Kanal Şu An Hangi Kutuya Tam Bakıyorsa Ona Kaydet:
        </div>
        <div class="row" style="margin-bottom:14px;">
          <button class="btn btn-save-bin" onclick="saveCurrentToBin(1)">📌 Kutu 1'e Kaydet</button>
          <button class="btn btn-save-bin" onclick="saveCurrentToBin(2)">📌 Kutu 2'ye Kaydet</button>
          <button class="btn btn-save-bin" onclick="saveCurrentToBin(3)">📌 Kutu 3'e Kaydet</button>
          <button class="btn btn-save-bin" onclick="saveCurrentToBin(4)">📌 Kutu 4'e Kaydet</button>
          <button class="btn btn-save-bin" onclick="saveCurrentToBin(5)">📌 Kutu 5'e Kaydet</button>
        </div>

        <div style="font-size:12.5px; color:#cbd5e1; margin-bottom:4px; font-weight:700;">
          ✏️ Veya 5 Kutunun Açısını Elle Girip Kaydedin:
        </div>
        <div class="bin-inputs">
          <div class="bin-input-box"><label>Kutu 1</label><input type="number" id="inB1" min="0" max="180" value="58"></div>
          <div class="bin-input-box"><label>Kutu 2</label><input type="number" id="inB2" min="0" max="180" value="74"></div>
          <div class="bin-input-box"><label>Kutu 3</label><input type="number" id="inB3" min="0" max="180" value="90"></div>
          <div class="bin-input-box"><label>Kutu 4</label><input type="number" id="inB4" min="0" max="180" value="106"></div>
          <div class="bin-input-box"><label>Kutu 5</label><input type="number" id="inB5" min="0" max="180" value="122"></div>
        </div>

        <div class="row" style="margin-top:10px;">
          <button class="btn btn-sm" style="background:#16a34a; flex:1;" onclick="saveAllBinInputs()">💾 5 Kutu Açısını Kaydet</button>
          <button class="btn btn-sm btn-nudge" onclick="applySymmetric(16)">Simetrik ±16°</button>
          <button class="btn btn-sm btn-nudge" onclick="applySymmetric(20)">Simetrik ±20°</button>
          <button class="btn btn-sm btn-nudge" onclick="reverseBinOrder()">🔄 Sırayı Ters Çevir (1↔5)</button>
        </div>
      </div>

      <!-- HIZ, PİN VE MOTOR KORUMA AYARLARI -->
      <div class="card">
        <h2>⚙️ Motor Hızı, Pin ve Koruma Ayarları</h2>

        <div style="margin-bottom:12px;">
          <div style="display:flex; justify-content:space-between; font-size:13.5px; margin-bottom:4px;">
            <span>🐢 Kanal Dönüş Yumuşaklığı (Adım Gecikmesi):</span>
            <b id="lblStepMs">22 ms/derece</b>
          </div>
          <input type="range" id="stepMs" min="6" max="55" value="22"
            oninput="document.getElementById('lblStepMs').innerText=this.value+' ms/derece'"
            onchange="saveMotorConfig()">
          <div style="font-size:11.5px; color:var(--muted);">Değer büyüdükçe 65 cm kanal daha yavaş ve sarsıntısız döner (20-28 ms idealdir).</div>
        </div>

        <div class="row" style="justify-content:space-between; margin-bottom:10px;">
          <label style="font-size:13px; color:#cbd5e1;">SG90 (Kanal) Sinyal Pini:</label>
          <select id="chutePinSelect" onchange="savePins()">
            <option value="26">GPIO 26 (P26)</option>
            <option value="25" selected>GPIO 25 (P25 - Kanal)</option>
            <option value="27">GPIO 27 (P27)</option>
            <option value="13">GPIO 13 (P13)</option>
            <option value="14">GPIO 14 (P14)</option>
            <option value="18">GPIO 18 (P18)</option>
            <option value="19">GPIO 19 (P19)</option>
            <option value="32">GPIO 32 (P32)</option>
            <option value="33">GPIO 33 (P33)</option>
          </select>
        </div>

        <div class="row" style="justify-content:space-between; margin-bottom:10px;">
          <label style="font-size:13px; color:#cbd5e1;">MG995 (Kapak) Sinyal Pini:</label>
          <select id="lidPinSelect" onchange="savePins()">
            <option value="25">GPIO 25 (P25)</option>
            <option value="26" selected>GPIO 26 (P26 - Kapak)</option>
            <option value="27">GPIO 27 (P27)</option>
            <option value="13">GPIO 13 (P13)</option>
            <option value="14">GPIO 14 (P14)</option>
          </select>
        </div>

        <div class="row" style="margin-top:8px;">
          <input type="checkbox" id="holdPos" onchange="saveMotorConfig()" style="width:17px; height:17px;">
          <label for="holdPos" style="font-size:13px; cursor:pointer; color:#cbd5e1;">
            Hedefe varınca torku açık tut (İşaretli değilse varıştan 0.5 sn sonra sinyali keser, ısınmayı/vızıltıyı önler)
          </label>
        </div>
      </div>
    </div>
  </div>

  <!-- Sistem Günlüğü -->
  <div class="card">
    <h2>📋 Canlı Haberleşme ve İşlem Günlüğü</h2>
    <div id="logBox" class="log-box">Başlatılıyor...</div>
  </div>
</div>

<script>
let uiReady = false;
let currentAngle = 90;
let currentBins = [58, 74, 90, 106, 122];
let activeBin = 3;
let boxHitAreas = [];

const canvas = document.getElementById('radarCanvas');
const ctx = canvas.getContext('2d');

function drawRadar() {
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  if (!rect.width) return;
  if (canvas.width !== Math.round(rect.width * dpr) || canvas.height !== Math.round(245 * dpr)) {
    canvas.width = Math.round(rect.width * dpr);
    canvas.height = Math.round(245 * dpr);
  }
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const W = rect.width, H = 245;

  ctx.clearRect(0, 0, W, H);

  const px = W / 2;
  const py = 42;
  const arcR = 165;
  const railR = 105;
  const chuteLen = 140;

  // Arka plan kılavuz yayları
  ctx.strokeStyle = '#1e293b';
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.arc(px, py, arcR, 0.12 * Math.PI, 0.88 * Math.PI);
  ctx.stroke();

  // Kavisli destek rayı
  ctx.strokeStyle = 'rgba(245, 158, 11, 0.45)';
  ctx.lineWidth = 6;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.arc(px, py, railR, 0.2 * Math.PI, 0.8 * Math.PI);
  ctx.stroke();

  // 5 Kutu çizimi (90 derece tam aşağı dikey eksen)
  boxHitAreas = [];
  currentBins.forEach((bDeg, idx) => {
    const rad = (90 + (bDeg - 90)) * Math.PI / 180;
    const bx = px + arcR * Math.cos(rad);
    const by = py + arcR * Math.sin(rad);
    boxHitAreas.push({bin: idx + 1, x: bx, y: by, r: 26});

    ctx.save();
    ctx.translate(bx, by);
    ctx.rotate(rad - Math.PI / 2);

    const isSelected = (activeBin === idx + 1);
    ctx.fillStyle = isSelected ? 'rgba(34, 197, 94, 0.28)' : '#172033';
    ctx.strokeStyle = isSelected ? '#22c55e' : '#475569';
    ctx.lineWidth = isSelected ? 2.5 : 1.5;
    ctx.beginPath();
    ctx.roundRect(-22, -16, 44, 32, 6);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#f8fafc';
    ctx.font = 'bold 11.5px Segoe UI, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('K' + (idx + 1), 0, 1);
    ctx.fillStyle = '#94a3b8';
    ctx.font = '10px Segoe UI, sans-serif';
    ctx.fillText(bDeg + '°', 0, 12);
    ctx.restore();
  });

  // Dönen U-Kanal çizimi
  const cRad = (90 + (currentAngle - 90)) * Math.PI / 180;
  ctx.save();
  ctx.translate(px, py);
  ctx.rotate(cRad - Math.PI / 2);

  // Hizalama lazeri kesikli çizgi
  ctx.strokeStyle = 'rgba(56, 189, 248, 0.5)';
  ctx.setLineDash([4, 4]);
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(0, chuteLen);
  ctx.lineTo(0, arcR);
  ctx.stroke();
  ctx.setLineDash([]);

  // U-Kanal gövde
  ctx.fillStyle = '#334155';
  ctx.strokeStyle = '#38bdf8';
  ctx.lineWidth = 2;
  ctx.fillRect(-13, 0, 26, chuteLen);
  ctx.strokeRect(-13, 0, 26, chuteLen);
  ctx.restore();

  // MG995 Merkez Noktası
  ctx.fillStyle = '#ef4444';
  ctx.beginPath();
  ctx.arc(px, py, 14, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#ffffff';
  ctx.font = 'bold 10px Segoe UI, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('SG90 (' + currentAngle + '°)', px, py - 20);
  ctx.textAlign = 'left';
}

canvas.addEventListener('click', (e) => {
  const rect = canvas.getBoundingClientRect();
  const mx = e.clientX - rect.left;
  const my = e.clientY - rect.top;
  for (const item of boxHitAreas) {
    if (Math.hypot(mx - item.x, my - item.y) <= item.r) {
      goBin(item.bin);
      return;
    }
  }
});

async function sendCmd(cmd, wait_complete) {
  const res = await fetch('/api/command', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({cmd, wait_complete})
  });
  const data = await res.json();
  if (!data.ok && data.error) {
    alert(data.error);
  }
  pollState();
}

function goBin(b) {
  sendCmd('BIN ' + b, true);
}

function gotoSliderAngle() {
  const val = Number(document.getElementById('testSlider').value);
  sendCmd('GOTO ' + val, true);
}

function setExactAngle(deg) {
  deg = Math.max(0, Math.min(180, deg));
  document.getElementById('testSlider').value = deg;
  document.getElementById('lblSliderAngle').innerText = deg + '°';
  sendCmd('GOTO ' + deg, true);
}

function nudge(delta) {
  const base = Number(document.getElementById('testSlider').value);
  setExactAngle(base + delta);
}

function saveCurrentToBin(b) {
  const deg = Number(document.getElementById('testSlider').value);
  document.getElementById('inB' + b).value = deg;
  sendCmd(`SAVEBIN ${b} ${deg}`, false);
}

function saveAllBinInputs() {
  const vals = [1,2,3,4,5].map(i => Math.max(0, Math.min(180, Number(document.getElementById('inB'+i).value) || 90)));
  sendCmd(`SETBINS ${vals.join(' ')}`, false);
}

function applySymmetric(step) {
  const center = Number(document.getElementById('inB3').value) || 90;
  const vals = [center - 2*step, center - step, center, center + step, center + 2*step]
    .map(v => Math.max(0, Math.min(180, v)));
  vals.forEach((v, idx) => { document.getElementById('inB' + (idx+1)).value = v; });
  sendCmd(`SETBINS ${vals.join(' ')}`, false);
}

function reverseBinOrder() {
  const vals = [1,2,3,4,5].map(i => Number(document.getElementById('inB'+i).value)).reverse();
  vals.forEach((v, idx) => { document.getElementById('inB' + (idx+1)).value = v; });
  sendCmd(`SETBINS ${vals.join(' ')}`, false);
}

function saveMotorConfig() {
  const stepMs = document.getElementById('stepMs').value;
  const holdPos = document.getElementById('holdPos').checked ? 1 : 0;
  sendCmd(`CONFIG ${stepMs} ${holdPos} 500 2400 ${document.getElementById("lidClosedNew").value} ${document.getElementById("lidOpenNew").value} 3000`, false);
}

function savePins() {
  const cPin = document.getElementById('chutePinSelect').value;
  const lPin = document.getElementById('lidPinSelect').value;
  if (cPin === lPin) {
    alert('MG995 ve SG90 pinleri aynı olamaz! Lütfen farklı iki pin seçin.');
    return;
  }
  sendCmd(`PINS ${cPin} ${lPin}`, false);
}

async function changePort() {
  const port = document.getElementById('portSelect').value;
  await fetch('/api/connect', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({port})
  });
  pollState();
}

async function uploadFirmware() {
  await fetch('/api/upload', {method: 'POST'});
  pollState();
}

async function pollState() {
  try {
    const res = await fetch('/api/state');
    const data = await res.json();
    const st = data.status || {};

    currentAngle = st.angle ?? 90;
    activeBin = st.active_bin ?? 0;
    if (Array.isArray(st.bins) && st.bins.length === 5) {
      currentBins = st.bins;
    }

    document.getElementById('stateText').innerText = st.state || 'BİLİNMİYOR';
    document.getElementById('mAngle').innerText = currentAngle + '°';
    document.getElementById('mBin').innerText = activeBin >= 1 && activeBin <= 5 ? ('Kutu ' + activeBin) : 'Manuel';
    document.getElementById('mPulse').innerText = st.pulse_us ? (st.pulse_us + ' µs') : 'Dinlenmede (0 µs)';
    document.getElementById('mPin').innerText = 'GPIO ' + (st.pin ?? 25);
    document.getElementById('mBins').innerText = currentBins.join('° · ') + '°';

    // Kutu butonlarını güncelle
    for (let i = 1; i <= 5; i++) {
      document.getElementById('degBin' + i).innerText = currentBins[i - 1] + '°';
      const btn = document.getElementById('btnBin' + i);
      btn.className = (activeBin === i) ? 'btn btn-bin active' : 'btn btn-bin';
    }

    // Bağlantı rozeti
    const badge = document.getElementById('connBadge');
    if (data.uploading) {
      badge.className = 'badge badge-warn';
      badge.innerText = "⏳ Yazılım ESP32'ye Yükleniyor...";
    } else if (data.connected && data.fw_ready) {
      badge.className = 'badge badge-ok';
      badge.innerText = '✅ ' + data.port + ' Bağlı (Yeni Görevler Hazır)';
    } else if (data.connected && !data.fw_ready) {
      badge.className = 'badge badge-warn';
      badge.innerText = '⚠️ ' + data.port + ' Bağlı (Kod Yüklenmeli)';
    } else {
      badge.className = 'badge badge-err';
      badge.innerText = '🔌 ESP32 USB Bekleniyor (' + data.port + ')';
    }

    document.getElementById('fwAlert').style.display = (data.connected && !data.fw_ready && !data.uploading) ? 'block' : 'none';

    // Port seçenekleri
    const sel = document.getElementById('portSelect');
    if (sel.options.length !== data.ports.length) {
      sel.innerHTML = '';
      data.ports.forEach(p => {
        const opt = document.createElement('option');
        opt.value = p.device;
        opt.innerText = p.device + ' (' + p.description + ')';
        if (p.device === data.port) opt.selected = true;
        sel.appendChild(opt);
      });
    }

    if (!uiReady) {
      document.getElementById("lidClosedNew").value = st.lid_closed ?? 90;
      document.getElementById("lidOpenNew").value = st.lid_open ?? 90;
      currentBins.forEach((v, idx) => { document.getElementById('inB' + (idx + 1)).value = v; });
      document.getElementById('testSlider').value = currentAngle;
      document.getElementById('lblSliderAngle').innerText = currentAngle + '°';
      document.getElementById('stepMs').value = st.step_ms ?? 22;
      document.getElementById('lblStepMs').innerText = (st.step_ms ?? 22) + ' ms/derece';
      document.getElementById('holdPos').checked = !!st.hold_pos;
      document.getElementById('chutePinSelect').value = String(st.pin ?? 25);
      document.getElementById('lidPinSelect').value = String(st.lid_pin ?? 26);
      if (data.fw_ready) uiReady = true;
    } else if (document.activeElement.tagName !== 'INPUT') {
      currentBins.forEach((v, idx) => { document.getElementById('inB' + (idx + 1)).value = v; });
      document.getElementById('testSlider').value = currentAngle;
      document.getElementById('lblSliderAngle').innerText = currentAngle + '°';
    }

    drawRadar();

    const logBox = document.getElementById('logBox');
    const text = data.uploading ? data.upload_log : (data.logs || []).join('\\n');
    if (logBox.innerText !== text) {
      logBox.innerText = text;
      logBox.scrollTop = logBox.scrollHeight;
    }
  } catch (err) {}
}

window.addEventListener('resize', drawRadar);
setInterval(pollState, 850);
pollState();
</script>
</body>
</html>
"""


class RequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/index"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/state":
            self._send_json({
                "connected": controller.connected,
                "port": controller.port_name,
                "ports": controller.available_ports(),
                "fw_ready": controller.fw_ready,
                "uploading": controller.uploading,
                "upload_log": controller.upload_log,
                "last_error": controller.last_error,
                "status": controller.status,
                "logs": controller.logs,
            })
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = {}

        if self.path == "/api/command":
            cmd = payload.get("cmd", "STATUS")
            wait_c = bool(payload.get("wait_complete", False))
            res = controller.send_command(cmd, wait_complete=wait_c)
            self._send_json(res)
        elif self.path == "/api/connect":
            port = payload.get("port", controller.port_name)
            controller.connect(port)
            self._send_json({"ok": controller.connected and controller.fw_ready, "connected": controller.connected, "fw_ready": controller.fw_ready, "error": controller.last_error})
        elif self.path == "/api/upload":
            res = controller.upload_firmware()
            self._send_json(res)
        else:
            self.send_error(404)



def main():
    import runpy
    runpy.run_path(str(BASE_DIR / "servo_siteleri.py"), run_name="__main__")

if __name__ == "__main__":
    main()
