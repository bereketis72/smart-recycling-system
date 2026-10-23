"""Çalışan yerel sunucuya entegrasyon kontrolü; demo olayları kaydeder."""
import json
from urllib.request import urlopen, Request
from urllib.error import HTTPError

BASE = "http://127.0.0.1:8765"


def post(path, data):
    request = Request(BASE + path, data=json.dumps(data).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=5) as response:
        return json.load(response)


with urlopen(BASE, timeout=5) as response:
    assert "Donanımsız simülasyon" in response.read().decode("utf-8")
post("/api/clear", {})
assert post("/api/simulate", {"category": "plastic", "score": .95})["status"] == "sorted"
assert post("/api/simulate", {"category": "plastic", "score": .95})["reason"] == "input_not_clear"
post("/api/clear", {})
post("/api/bins", {"category": "glass", "fill_pct": 95, "sensor_ok": True})
assert post("/api/simulate", {"category": "glass", "score": .95})["reason"] == "bin_full"
try:
    post("/api/simulate", {"category": "bad", "score": .95})
    raise AssertionError("Geçersiz kategori kabul edildi")
except HTTPError as error:
    assert error.code == 400
with urlopen(BASE + "/api/events", timeout=5) as response:
    assert len(json.load(response)) >= 3
post("/api/bins", {"category": "glass", "fill_pct": 0, "sensor_ok": True})
post("/api/clear", {})
print("HTTP kontrolleri geçti: panel, çevrim, giriş kilidi, dolu hedef, doğrulama, kayıt geçmişi")
