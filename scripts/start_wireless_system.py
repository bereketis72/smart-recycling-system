"""Auto-discover wireless camera & controller ESP32s on LAN and launch 8870 (MSSQL), 8890, 8897, 8898, and 8899."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import ipaddress
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.request import Request, urlopen
import webbrowser

ROOT = Path(__file__).resolve().parents[1]


def _local_ipv4_addresses() -> list[ipaddress.IPv4Address]:
    out = subprocess.check_output(["ipconfig"], text=True, encoding="utf-8", errors="ignore")
    ips: list[ipaddress.IPv4Address] = []
    for line in out.splitlines():
        if "IPv4" in line and ":" in line:
            ip_str = line.split(":", 1)[1].strip().split("(")[0].strip()
            try:
                ip = ipaddress.IPv4Address(ip_str)
            except ValueError:
                continue
            if not ip.is_private or ip.is_loopback or str(ip).startswith("169.254."):
                continue
            ips.append(ip)
    ips.sort(key=lambda a: 0 if str(a).startswith("172.20.10.") else 1)
    return ips


def _local_ipv4_networks() -> list[ipaddress.IPv4Network]:
    nets: list[ipaddress.IPv4Network] = []
    seen: set[str] = set()
    for ip in _local_ipv4_addresses():
        prefix = 28 if str(ip).startswith("172.20.10.") else 24
        net = ipaddress.IPv4Network(f"{ip}/{prefix}", strict=False)
        if str(net) not in seen:
            seen.add(str(net))
            nets.append(net)
    return nets


def discover_btu_devices(test_key: str, timeout: float = 1.2) -> dict[str, str]:
    found: dict[str, str] = {}
    for net in _local_ipv4_networks():
        def _probe(ip_obj: ipaddress.IPv4Address) -> tuple[str, str] | None:
            ip_s = str(ip_obj)
            try:
                req = Request(f"http://{ip_s}/health", headers={"X-BTU-Key": test_key})
                with urlopen(req, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    role = data.get("role")
                    if role in ("camera", "controller") and data.get("transport") == "wifi":
                        return role, ip_s
            except Exception:
                return None
            return None

        with ThreadPoolExecutor(max_workers=32) as pool:
            for res in pool.map(_probe, net.hosts()):
                if res:
                    found[res[0]] = res[1]
        if "camera" in found and "controller" in found:
            break
    return found


def _free_btu_ports(ports: tuple[int, ...] = (8870, 8890, 8897, 8898, 8899)) -> None:
    try:
        out = subprocess.check_output(["netstat", "-ano"], text=True, encoding="utf-8", errors="ignore")
    except Exception:
        return
    pids: set[str] = set()
    for line in out.splitlines():
        if "LISTENING" not in line:
            continue
        parts = line.split()
        if len(parts) < 5:
            continue
        local_addr, pid = parts[1], parts[-1]
        for port in ports:
            if local_addr.endswith(f":{port}") and pid.isdigit() and pid != "0":
                pids.add(pid)
    for pid in pids:
        subprocess.run(["taskkill", "/F", "/PID", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if pids:
        time.sleep(1.0)


def main() -> int:
    prep = ROOT / "data" / "wifi" / "preparation.json"
    if not prep.is_file():
        print("HATA: data/wifi/preparation.json bulunamadı.", flush=True)
        return 1
    key = json.loads(prep.read_text(encoding="utf-8")).get("test_key", "")
    print("Ağ üzerinde kablosuz Kamera ve Kontrol ESP32 kartları aranıyor...", flush=True)
    found: dict[str, str] = {}
    for attempt in range(1, 7):
        found = discover_btu_devices(key)
        if "camera" in found and "controller" in found:
            break
        print(f"  Deneme {attempt}/6 — Bulunanlar: {found} (3 sn bekleniyor...)", flush=True)
        time.sleep(3.0)

    if "camera" not in found or "controller" not in found:
        print(f"HATA: İki kart da bulunamadı. Bulunan: {found}", flush=True)
        return 2

    cam_ip = found["camera"]
    ctrl_ip = found["controller"]
    print(f"Bulundu -> Kamera: {cam_ip} | Kontrol/Sensör/Servo: {ctrl_ip}", flush=True)

    _free_btu_ports()
    py = sys.executable
    procs = [
        subprocess.Popen(
            [py, "-m", "scripts.start_presentation", "--host", "0.0.0.0", "--mssql", "--device", "--quiet"],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ),
        subprocess.Popen(
            [py, "-m", "scripts.start_camera_panel", "--wifi-ip", cam_ip],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ),
        subprocess.Popen(
            [py, "integrations/kapak_panel/kapak_ekrani.py", "--wifi-ip", ctrl_ip],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ),
        subprocess.Popen(
            [py, "integrations/kanal_panel/kanal_ekrani.py"],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ),
        subprocess.Popen(
            [py, "integrations/auto_sort/otomatik_ayirma_sitesi.py", "--host", "0.0.0.0"],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ),
    ]
    time.sleep(3.0)
    webbrowser.open("http://127.0.0.1:8899/")
    webbrowser.open("http://127.0.0.1:8870/")
    local_ips = _local_ipv4_addresses()
    pc_ip = str(local_ips[0]) if local_ips else "127.0.0.1"
    print("", flush=True)
    print("==========================================================", flush=True)
    print("HAZIR — TUM KABLOSUZ SISTEM + SQL SERVER CALISIYOR!", flush=True)
    print("", flush=True)
    print("TELEFONDAN GIRILECEK ADRESLER (Safari veya Chrome):", flush=True)
    print(f"  1) Kontrol & Analiz (8899) : http://{pc_ip}:8899", flush=True)
    print(f"  2) Sunum Dashboard  (8870) : http://{pc_ip}:8870", flush=True)
    print("==========================================================", flush=True)
    print("(Bu pencere acik kaldigi surece sistem calisir. Kapatmak icin pencereyi kapatin.)", flush=True)
    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        pass
    finally:
        for p in procs:
            p.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
