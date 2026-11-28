# -*- coding: utf-8 -*-
"""
ESP32 Hazne Kapağı Servo Test ve Kontrol Ekranı
Çalıştırmak için: SERVO_EKRANI_BASLAT.cmd dosyasına çift tıklayın.
Tarayıcıda otomatik olarak http://127.0.0.1:8895 adresini açar.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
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
HOST = "127.0.0.1"
PORT = 8895


class ServoController:
    def __init__(self):
        self.lock = threading.Lock()
        self.ser = None
        self.port_name = "COM8"
        self.connected = False
        self.fw_ready = False
        self.uploading = False
        self.upload_log = ""
        self.last_error = ""
        self.logs = []
        self.status = {
            "fw": "Bilinmiyor",
            "pin": 26,
            "armed": False,
            "angle": 126,
            "pulse_us": 0,
            "closed_angle": 126,
            "open_angle": 55,
            "hold_ms": 3000,
            "step_ms": 20,
            "hold_close": True,
            "state": "BAGLANTI BEKLENIYOR"
        }
        self._auto_select_port()
        self.connect(self.port_name)

    def add_log(self, msg):
        ts = time.strftime("%H:%M:%S")
        entry = f"[{ts}] {msg}"
        self.logs.append(entry)
        if len(self.logs) > 80:
            self.logs = self.logs[-80:]

    def available_ports(self):
        result = []
        for p in list_ports.comports():
            result.append({"device": p.device, "description": p.description})
        return result

    def _auto_select_port(self):
        ports = [p.device for p in list_ports.comports()]
        if "COM8" in ports:
            self.port_name = "COM8"
        elif ports:
            self.port_name = ports[-1]

    def disconnect(self):
        if self.ser is not None:
            try:
                self.ser.close()
            except Exception:
                pass
        self.ser = None
        self.connected = False

    def connect(self, port_name=None):
        with self.lock:
            if port_name:
                self.port_name = port_name
            self.disconnect()
            try:
                self.ser = serial.Serial(self.port_name, 115200, timeout=0.6)
                time.sleep(0.25)
                self.ser.reset_input_buffer()
                self.connected = True
                self.last_error = ""
                self.add_log(f"{self.port_name} portuna bağlanıldı.")
                self._query_status_locked()
            except Exception as e:
                self.connected = False
                self.fw_ready = False
                self.last_error = f"{self.port_name} açılamadı: {e}"
                self.status["state"] = "PORT ACILAMADI"
                self.add_log(self.last_error)

    def _query_status_locked(self):
        if not self.connected or not self.ser:
            return
        try:
            self.ser.reset_input_buffer()
            self.ser.write(b"STATUS\n")
            self.ser.flush()
            deadline = time.time() + 1.2
            while time.time() < deadline:
                raw = self.ser.readline()
                if not raw:
                    continue
                line = raw.decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                if "BTU_IDLE_RESET" in line:
                    self.fw_ready = False
                    self.status["fw"] = "BTU_IDLE_RESET (Pasif Yazılım)"
                    self.status["state"] = "ESP32'YE SERVO KODU YUKLENMELI (Yukaridaki Butona Basin)"
                    self.add_log("ESP32 üzerinde pasif sıfırlama yazılımı var. 'ESP32'ye Servo Kodunu Yükle' butonuna basın.")
                    return
                if line.startswith("{") and line.endswith("}"):
                    data = json.loads(line)
                    if data.get("type") == "status":
                        self.status.update(data)
                        self.fw_ready = (data.get("fw") == "BTU_SERVO_SCREEN_V1")
                        return
        except Exception as e:
            self.last_error = f"Seri haberleşme hatası: {e}"
            self.add_log(self.last_error)

    def send_command(self, cmd, wait_complete=False):
        with self.lock:
            if self.uploading:
                return {"ok": False, "error": "Şu an ESP32'ye yazılım yükleniyor, lütfen bekleyin."}
            if not self.connected or not self.ser:
                self.connect(self.port_name)
                if not self.connected:
                    return {"ok": False, "error": self.last_error or "ESP32 bağlı değil."}

            try:
                self.add_log(f"Komut gönderildi: {cmd}")
                self.ser.reset_input_buffer()
                self.ser.write((cmd.strip() + "\n").encode("utf-8"))
                self.ser.flush()

                timeout = 12.0 if wait_complete else 2.5
                deadline = time.time() + timeout
                while time.time() < deadline:
                    raw = self.ser.readline()
                    if not raw:
                        if not wait_complete:
                            break
                        continue
                    line = raw.decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue
                    if "BTU_IDLE_RESET" in line:
                        self.fw_ready = False
                        self.status["fw"] = "BTU_IDLE_RESET (Pasif Yazılım)"
                        self.status["state"] = "ONCE ESP32'YE SERVO KODUNU YUKLEYIN"
                        return {
                            "ok": False,
                            "error": "ESP32 içinde şu an pasif sıfırlama kodu var. Lütfen ekrandaki '1. Adım: ESP32'ye Servo Kodunu Yükle' butonuna tıklayın."
                        }
                    if line.startswith("{") and line.endswith("}"):
                        data = json.loads(line)
                        if data.get("type") == "status":
                            self.status.update(data)
                            self.fw_ready = True
                            state_str = data.get("state", "")
                            self.add_log(f"Durum: {state_str} | Açı: {data.get('angle')}° | PWM: {data.get('pulse_us')} us")
                            # Hareket bitti durumları
                            if not wait_complete:
                                break
                            if any(fin in state_str for fin in ["KAPANDI", "KAPAK ACIK", "TUTULUYOR", "DURDURULDU", "GUNCELLENDI", "DEGISTIRILDI"]):
                                if "BEKLENIYOR" not in state_str and "ACILIYOR" not in state_str and "KAPATILIYOR" not in state_str and "GIDILIYOR" not in state_str:
                                    break
                return {"ok": True, "status": self.status}
            except Exception as e:
                self.last_error = str(e)
                self.add_log(f"Hata: {e}")
                self.disconnect()
                return {"ok": False, "error": str(e)}

    def upload_firmware(self):
        if self.uploading:
            return {"ok": False, "error": "Yükleme zaten devam ediyor."}

        def _worker():
            with self.lock:
                self.uploading = True
                self.upload_log = "ESP32'ye servo kontrol yazılımı derleniyor ve yükleniyor...\n"
                self.status["state"] = "ESP32'YE YAZILIM YUKLENIYOR..."
                target_port = self.port_name
                self.disconnect()

            try:
                env = os.environ.copy()
                if BTU_PIO_TOOLS.exists():
                    existing = env.get("PYTHONPATH", "")
                    env["PYTHONPATH"] = str(BTU_PIO_TOOLS) + (os.pathsep + existing if existing else "")
                if BTU_PIO_CORE.exists():
                    env["PLATFORMIO_CORE_DIR"] = str(BTU_PIO_CORE)

                cmd = [
                    sys.executable, "-m", "platformio", "run",
                    "--project-dir", str(FIRMWARE_DIR),
                    "-e", "esp32_servo",
                    "-t", "upload",
                    "--upload-port", target_port
                ]
                self.add_log(f"PlatformIO yüklemesi başlatıldı ({target_port})...")
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    env=env
                )
                lines = []
                for line in proc.stdout:
                    lines.append(line)
                    self.upload_log = "".join(lines[-35:])
                proc.wait()
                if proc.returncode == 0:
                    self.add_log("ESP32 yazılım yüklemesi BAŞARILI!")
                    self.upload_log += "\n✅ YÜKLEME BAŞARILI! Bağlantı yeniden kuruluyor..."
                else:
                    self.add_log(f"Yükleme hatası (Kod: {proc.returncode})")
                    self.upload_log += f"\n❌ YÜKLEME BAŞARISIZ (Kod: {proc.returncode})"
            except Exception as e:
                self.upload_log += f"\n❌ Hata: {e}"
                self.add_log(f"Yükleme istisnası: {e}")
            finally:
                time.sleep(1.0)
                self.uploading = False
                self.connect(target_port)

        threading.Thread(target=_worker, daemon=True).start()
        return {"ok": True}


controller = ServoController()

HTML_PAGE = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ESP32 Hazne Kapağı Servo Kontrol Ekranı</title>
<style>
  :root {
    --bg: #0f172a;
    --card: #1e293b;
    --border: #334155;
    --text: #f8fafc;
    --muted: #94a3b8;
    --green: #22c55e;
    --blue: #3b82f6;
    --amber: #f59e0b;
    --red: #ef4444;
    --purple: #a855f7;
  }
  * { box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }
  body {
    margin: 0; padding: 20px;
    background: var(--bg); color: var(--text);
  }
  .container { max-width: 980px; margin: 0 auto; }
  h1 { margin: 0 0 6px 0; font-size: 24px; display: flex; align-items: center; gap: 10px; }
  .subtitle { color: var(--muted); font-size: 14px; margin-bottom: 18px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  @media (max-width: 760px) { .grid { grid-template-columns: 1fr; } }
  .card {
    background: var(--card); border: 1px solid var(--border);
    border-radius: 12px; padding: 18px; margin-bottom: 16px;
  }
  .card h2 { margin: 0 0 12px 0; font-size: 17px; color: #e2e8f0; border-bottom: 1px solid var(--border); padding-bottom: 8px; }
  .status-banner {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
    gap: 12px; padding: 14px 18px; border-radius: 10px;
    background: #0b1120; border: 1px solid var(--border); margin-bottom: 16px;
  }
  .badge {
    display: inline-block; padding: 6px 12px; border-radius: 999px;
    font-weight: 700; font-size: 13px;
  }
  .badge-ok { background: rgba(34,197,94,0.18); color: #4ade80; border: 1px solid #22c55e; }
  .badge-warn { background: rgba(245,158,11,0.18); color: #fbbf24; border: 1px solid #f59e0b; }
  .badge-err { background: rgba(239,68,68,0.18); color: #f87171; border: 1px solid #ef4444; }
  .btn {
    cursor: pointer; border: none; border-radius: 10px;
    padding: 14px 18px; font-size: 15px; font-weight: 700;
    color: white; transition: all 0.15s; display: inline-flex;
    align-items: center; justify-content: center; gap: 8px; width: 100%;
  }
  .btn:hover { filter: brightness(1.1); transform: translateY(-1px); }
  .btn:active { transform: translateY(0); }
  .btn-cycle { background: linear-gradient(135deg, #16a34a, #22c55e); font-size: 17px; padding: 18px; box-shadow: 0 4px 15px rgba(34,197,94,0.3); }
  .btn-open { background: var(--blue); }
  .btn-close { background: var(--amber); color: #0f172a; }
  .btn-stop { background: var(--red); }
  .btn-upload { background: linear-gradient(135deg, #7e22ce, #a855f7); }
  .btn-sm { padding: 8px 12px; font-size: 13px; width: auto; }
  .btn-outline { background: #334155; color: #f8fafc; }
  .row { display: flex; gap: 10px; align-items: center; margin-bottom: 12px; flex-wrap: wrap; }
  .control-group { margin-bottom: 14px; }
  .control-group label { display: flex; justify-content: space-between; font-size: 14px; margin-bottom: 6px; color: #cbd5e1; }
  .control-group input[type=range] { width: 100%; accent-color: var(--blue); cursor: pointer; }
  select, input[type=number] {
    background: #0f172a; color: white; border: 1px solid var(--border);
    padding: 8px 12px; border-radius: 8px; font-size: 14px;
  }
  .preset-bar { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 8px; }
  .log-box {
    background: #090d16; border: 1px solid var(--border); border-radius: 8px;
    padding: 12px; font-family: Consolas, monospace; font-size: 12.5px;
    height: 170px; overflow-y: auto; color: #93c5fd; white-space: pre-wrap;
  }
  .alert-box {
    background: rgba(245, 158, 11, 0.15); border: 2px solid #f59e0b;
    border-radius: 10px; padding: 14px; margin-bottom: 16px; display: none;
  }
  .metrics { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-top: 10px; }
  .metric { background: #0f172a; padding: 10px; border-radius: 8px; text-align: center; border: 1px solid var(--border); }
  .metric .label { font-size: 12px; color: var(--muted); }
  .metric .val { font-size: 18px; font-weight: 800; color: #38bdf8; margin-top: 2px; }
</style>
</head>
<body>
<div class="container">
  <h1>⚙️ ESP32 Hazne Kapağı — Canlı Servo Kontrol Ekranı</h1>
  <div class="subtitle">1. Çözüm Test Paneli: Sınırlandırılmış Açı (Ölü Nokta Korumalı) & Yumuşak Torklu Hareket</div>

  <!-- Pasif Firmware Uyarısı -->
  <div id="fwAlert" class="alert-box">
    <div style="font-weight:700; color:#fbbf24; margin-bottom:8px;">
      ⚠️ Dikkat: ESP32 içinde şu an hareket kapalı (BTU_IDLE_RESET) yazılımı var veya servo yazılımı henüz yüklenmedi!
    </div>
    <div style="font-size:13.5px; margin-bottom:10px;">
      Aşağıdaki mor butona tıklayarak ESP32'ye yeni servo yazılımını otomatik yükleyin (yaklaşık 20-30 saniye sürer).
    </div>
    <button class="btn btn-upload" onclick="uploadFirmware()">⚡ 1. Adım: ESP32'ye Servo Kodunu Şimdi Yükle (COM8)</button>
  </div>

  <!-- Üst Durum Çubuğu -->
  <div class="status-banner">
    <div>
      <div style="font-size:12px; color:var(--muted);">DURUM</div>
      <div id="stateText" style="font-size:18px; font-weight:800; color:#4ade80;">YÜKLENİYOR...</div>
    </div>
    <div class="row" style="margin:0;">
      <span id="connBadge" class="badge badge-warn">Bağlantı Kontrol Ediliyor</span>
      <select id="portSelect"></select>
      <button class="btn btn-sm btn-outline" onclick="changePort()">Bağlan / Yenile</button>
      <button class="btn btn-sm btn-upload" onclick="uploadFirmware()">⚡ ESP32'ye Kodu Yükle</button>
    </div>
  </div>

  <div class="metrics" style="margin-bottom:16px;">
    <div class="metric"><div class="label">Anlık Açı</div><div class="val" id="mAngle">-</div></div>
    <div class="metric"><div class="label">PWM Sinyali</div><div class="val" id="mPulse">-</div></div>
    <div class="metric"><div class="label">ESP32 Pin</div><div class="val" id="mPin">GPIO 26</div></div>
    <div class="metric"><div class="label">Kapalı → Açık</div><div class="val" id="mRange">126° → 55°</div></div>
  </div>

  <div class="grid">
    <!-- Sol Sütun: Hareket Butonları -->
    <div class="card">
      <h2>🎯 Hızlı Test ve Kontrol Butonları</h2>
      <p style="font-size:13px; color:var(--muted); margin-top:0;">
        Nesne algılandığında çalışacak senaryo: Kapak yumuşakça açılır, <b>3 saniye</b> açık bekler ve sıkışmadan geri kapanır.
      </p>

      <div style="margin-bottom:14px;">
        <button class="btn btn-cycle" onclick="sendCmd('CYCLE', true)">
          🚀 KAPAĞI AÇ → 3 SN BEKLE → KAPAT (Tam Test)
        </button>
      </div>

      <div class="row">
        <div style="flex:1;">
          <button class="btn btn-open" onclick="sendCmd('OPEN', true)">🔓 Sadece Kapağı AÇ</button>
        </div>
        <div style="flex:1;">
          <button class="btn btn-close" onclick="sendCmd('CLOSE', true)">🔒 Sadece Kapağı KAPAT</button>
        </div>
      </div>

      <div style="margin-top:10px;">
        <button class="btn btn-stop" onclick="sendCmd('STOP', false)">
          🛑 ACİL DURDUR (PWM Sinyalini Kes / Servoyu Bırak)
        </button>
      </div>

      <hr style="border:0; border-top:1px solid var(--border); margin:16px 0;">

      <h2>🧭 Manuel Açı Testi ve Pin Seçimi</h2>
      <div class="control-group">
        <label>
          <span>Manuel Açı Gönder (Anlık Deneme):</span>
          <b id="lblManualAngle">30°</b>
        </label>
        <div class="row">
          <input type="range" id="manualAngle" min="0" max="180" value="30" oninput="document.getElementById('lblManualAngle').innerText=this.value+'°'" style="flex:1;">
          <button class="btn btn-sm btn-outline" onclick="gotoManual()">Bu Açıya Git</button>
        </div>
      </div>

      <div class="row" style="justify-content:space-between; margin-top:10px;">
        <label style="font-size:13.5px; color:#cbd5e1;">ESP32 Sinyal Pini (Turuncu/Yeşil Kablo):</label>
        <div class="row" style="margin:0;">
          <select id="pinSelect" onchange="changePin()">
            <option value="26" selected>GPIO 26 (P26 - Mevcut)</option>
            <option value="25">GPIO 25 (P25)</option>
            <option value="13">GPIO 13 (P13)</option>
            <option value="14">GPIO 14 (P14)</option>
            <option value="18">GPIO 18 (P18)</option>
            <option value="19">GPIO 19 (P19)</option>
            <option value="23">GPIO 23 (P23)</option>
            <option value="27">GPIO 27 (P27)</option>
            <option value="32">GPIO 32 (P32)</option>
            <option value="33">GPIO 33 (P33)</option>
          </select>
        </div>
      </div>
    </div>

    <!-- Sağ Sütun: Açı Sınırlandırma (1. Çözüm) Ayarları -->
    <div class="card">
      <h2>🛠️ 1. Çözüm: Açı Sınırlandırma & Hız Ayarları</h2>
      <p style="font-size:13px; color:var(--muted); margin-top:0;">
        Tahta kolun 90° inip ölü noktada kilitlenmemesi için <b>Açık Açı</b> değerini <b>45° - 55°</b> civarında tutun.
      </p>

      <div class="control-group">
        <label><span>🔒 Kapalı Açı (Kapak Tam Kapalıyken):</span><b id="lblClosed">126°</b></label>
        <input type="range" id="closedAngle" min="0" max="180" value="126" oninput="updateLabels()" onchange="saveConfig()">
      </div>

      <div class="control-group">
        <label><span>🔓 Açık Açı (Kilitlenmemesi İçin 45°-55° Önerilir):</span><b id="lblOpen">55°</b></label>
        <input type="range" id="openAngle" min="0" max="180" value="55" oninput="updateLabels()" onchange="saveConfig()">
      </div>

      <div class="preset-bar" style="margin-bottom:14px;">
        <button class="btn btn-sm btn-outline" onclick="setPreset(10, 40)">Az Aç (10° → 40°)</button>
        <button class="btn btn-sm btn-outline" onclick="setPreset(10, 50)">Önerilen (10° → 50°)</button>
        <button class="btn btn-sm btn-outline" onclick="setPreset(10, 65)">Biraz Daha Aç (10° → 65°)</button>
        <button class="btn btn-sm btn-outline" style="background:#0284c7;" onclick="swapDirection()">🔄 Yönü Ters Çevir (Kapalı ↔ Açık)</button>
      </div>

      <div class="control-group">
        <label><span>⏱️ Açık Kalma Süresi (Saniye):</span><b id="lblHold">3.0 sn</b></label>
        <input type="range" id="holdMs" min="500" max="10000" step="500" value="3000" oninput="updateLabels()" onchange="saveConfig()">
      </div>

      <div class="control-group">
        <label><span>🐢 Hareket Yumuşaklığı (Adım Gecikmesi):</span><b id="lblStep">20 ms/derece</b></label>
        <input type="range" id="stepMs" min="5" max="50" step="1" value="20" oninput="updateLabels()" onchange="saveConfig()">
      </div>

      <div class="row" style="margin-top:10px;">
        <input type="checkbox" id="holdClose" checked onchange="saveConfig()" style="width:18px; height:18px;">
        <label for="holdClose" style="font-size:13.5px; cursor:pointer;">Kapandıktan sonra motor kapağı kapalı tutmaya devam etsin (Tork aktif)</label>
      </div>

      <button class="btn btn-sm btn-outline" style="width:100%; margin-top:8px;" onclick="saveConfig()">💾 Ayarları ESP32'ye Uygula</button>
    </div>
  </div>

  <!-- Log / Yükleme Kutusu -->
  <div class="card">
    <h2>📋 Canlı Sistem ve ESP32 Haberleşme Günlüğü</h2>
    <div id="logBox" class="log-box">Ekran başlatılıyor...</div>
  </div>
</div>

<script>
let uiInitialized = false;

function updateLabels() {
  const c = document.getElementById('closedAngle').value;
  const o = document.getElementById('openAngle').value;
  const h = document.getElementById('holdMs').value;
  const s = document.getElementById('stepMs').value;
  document.getElementById('lblClosed').innerText = c + '°';
  document.getElementById('lblOpen').innerText = o + '°';
  document.getElementById('lblHold').innerText = (h / 1000).toFixed(1) + ' sn';
  document.getElementById('lblStep').innerText = s + ' ms/derece';
  document.getElementById('mRange').innerText = c + '° → ' + o + '°';
}

function setPreset(c, o) {
  document.getElementById('closedAngle').value = c;
  document.getElementById('openAngle').value = o;
  updateLabels();
  saveConfig();
}

function swapDirection() {
  const c = document.getElementById('closedAngle').value;
  const o = document.getElementById('openAngle').value;
  document.getElementById('closedAngle').value = o;
  document.getElementById('openAngle').value = c;
  updateLabels();
  saveConfig();
}

async function saveConfig() {
  const c = document.getElementById('closedAngle').value;
  const o = document.getElementById('openAngle').value;
  const h = document.getElementById('holdMs').value;
  const s = document.getElementById('stepMs').value;
  const hc = document.getElementById('holdClose').checked ? 1 : 0;
  await sendCmd(`CONFIG ${c} ${o} ${h} ${s} ${hc}`, false);
}

async function gotoManual() {
  const a = document.getElementById('manualAngle').value;
  await sendCmd(`GOTO ${a}`, true);
}

async function changePin() {
  const p = document.getElementById('pinSelect').value;
  await sendCmd(`PIN ${p}`, false);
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

async function uploadFirmware() {
  await fetch('/api/upload', {method: 'POST'});
  pollState();
}

async function pollState() {
  try {
    const res = await fetch('/api/state');
    const data = await res.json();

    const st = data.status || {};
    document.getElementById('stateText').innerText = st.state || 'BİLİNMİYOR';
    document.getElementById('mAngle').innerText = (st.angle !== undefined ? st.angle + '°' : '-');
    document.getElementById('mPulse').innerText = (st.pulse_us ? st.pulse_us + ' µs' : 'Kapalı (0 µs)');
    document.getElementById('mPin').innerText = 'GPIO ' + (st.pin || 26);

    const badge = document.getElementById('connBadge');
    if (data.uploading) {
      badge.className = 'badge badge-warn';
      badge.innerText = '⏳ ESP32 Yazılımı Yükleniyor...';
    } else if (data.connected && data.fw_ready) {
      badge.className = 'badge badge-ok';
      badge.innerText = '✅ ' + data.port + ' Bağlı (Servo Hazır)';
    } else if (data.connected && !data.fw_ready) {
      badge.className = 'badge badge-warn';
      badge.innerText = '⚠️ ' + data.port + ' Bağlı (Servo Kodu Yüklenmeli)';
    } else {
      badge.className = 'badge badge-err';
      badge.innerText = '❌ Bağlantı Yok (' + data.port + ')';
    }

    document.getElementById('fwAlert').style.display = (!data.fw_ready && !data.uploading) ? 'block' : 'none';

    // Port listesi
    const sel = document.getElementById('portSelect');
    const currentVal = data.port;
    if (sel.options.length !== data.ports.length) {
      sel.innerHTML = '';
      data.ports.forEach(p => {
        const opt = document.createElement('option');
        opt.value = p.device;
        opt.innerText = p.device + ' (' + p.description + ')';
        if (p.device === currentVal) opt.selected = true;
        sel.appendChild(opt);
      });
    }

    if (!uiInitialized && data.fw_ready) {
      document.getElementById('closedAngle').value = st.closed_angle ?? 126;
      document.getElementById('openAngle').value = st.open_angle ?? 55;
      document.getElementById('holdMs').value = st.hold_ms ?? 3000;
      document.getElementById('stepMs').value = st.step_ms ?? 20;
      document.getElementById('holdClose').checked = st.hold_close !== false;
      document.getElementById('pinSelect').value = String(st.pin ?? 26);
      updateLabels();
      uiInitialized = true;
    }

    const logBox = document.getElementById('logBox');
    const text = data.uploading ? data.upload_log : (data.logs || []).join('\\n');
    if (logBox.innerText !== text) {
      logBox.innerText = text;
      logBox.scrollTop = logBox.scrollHeight;
    }
  } catch (e) {}
}

setInterval(pollState, 900);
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
            self._send_json({"ok": controller.connected})
        elif self.path == "/api/upload":
            res = controller.upload_firmware()
            self._send_json(res)
        else:
            self.send_error(404)


def main():
    server = ThreadingHTTPServer((HOST, PORT), RequestHandler)
    url = f"http://{HOST}:{PORT}/"
    print("=" * 60)
    print("ESP32 HAZNE KAPAGI SERVO KONTROL EKRANI BASLATILDI")
    print(f"Ekran Adresi: {url}")
    print("Kapatmak icin bu pencereyi kapatabilirsiniz.")
    print("=" * 60)

    # Eğer ESP32 bağlıysa ve içinde henüz servo yazılımı yoksa otomatik yüklemeyi başlat
    if controller.connected and not controller.fw_ready:
        print("ESP32 üzerinde pasif yazılım algılandı. Servo yazılımı otomatik yükleniyor...")
        controller.upload_firmware()

    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        controller.disconnect()


if __name__ == "__main__":
    main()
