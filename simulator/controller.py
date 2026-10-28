"""Donanım sürücülerinden bağımsız, motor komutu üretmeyen karar simülasyonu."""
from dataclasses import dataclass
from datetime import datetime, timezone
import math
from uuid import uuid4

CATEGORIES = ("glass", "metal", "plastic", "paper", "other")
LABELS = dict(zip(CATEGORIES, ("Cam", "Metal", "Plastik", "Kağıt", "Diğer")))


def number(value, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Sayısal değer gerekli")
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"Değer {low}–{high} aralığında olmalı")
    return float(value)


def fullness(distance_cm, empty_cm, full_cm):
    """Geçersiz ölçümü boş bölme saymaz; kalibrasyon sınırlarında kırpar."""
    if distance_cm is None:
        return None
    distance_cm = number(distance_cm, 0.01, 500)
    empty_cm = number(empty_cm, 0.01, 500)
    full_cm = number(full_cm, 0.01, 500)
    if empty_cm <= full_cm:
        raise ValueError("Boş mesafesi dolu mesafesinden büyük olmalı")
    return round(max(0, min(100, 100 * (empty_cm - distance_cm) / (empty_cm - full_cm))), 1)


@dataclass
class Bin:
    fill_pct: float = 0
    sensor_ok: bool = True


class Controller:
    def __init__(self):
        self.bins = {category: Bin() for category in CATEGORIES}
        self.score_threshold = 0.80  # Başlangıç varsayımı; model testinde ayarlanır.
        self.full_threshold = 90.0  # Başlangıç varsayımı; mekanik kalibrasyon gerekir.
        self.awaiting_clear = False

    def set_bin(self, category, fill_pct, sensor_ok):
        if category not in self.bins or not isinstance(sensor_ok, bool):
            raise ValueError("Geçersiz bölme veya sensör durumu")
        self.bins[category] = Bin(number(fill_pct, 0, 100), sensor_ok)

    def clear_input(self):
        # Gerçekte giriş sensörünün kararlı boş ölçümüyle tetiklenecek.
        self.awaiting_clear = False

    def process(self, category, score, camera_ok=True, *, prediction_ok=True):
        if category not in CATEGORIES:
            raise ValueError("Bilinmeyen sınıf; other ayrı bir eğitim sınıfıdır")
        score = number(score, 0, 1)
        if not isinstance(camera_ok, bool):
            raise ValueError("camera_ok boolean olmalı")
        if not isinstance(prediction_ok, bool):
            raise ValueError("prediction_ok boolean olmalı")
        trace = ["IDLE"]
        status = "blocked"
        target = None
        if self.awaiting_clear:
            reason = "input_not_clear"
            trace.append("WAIT_CLEAR")
        else:
            self.awaiting_clear = True
            trace += ["OBJECT_DETECTED", "CLASSIFY"]
            if not camera_ok:
                reason = "camera_timeout"
            elif score < self.score_threshold:
                reason = "low_score"
            elif not prediction_ok:
                reason = "uncertain_prediction"
            elif not self.bins[category].sensor_ok:
                reason = "sensor_invalid"
            elif self.bins[category].fill_pct >= self.full_threshold:
                reason = "bin_full"
            else:
                target = category
                status, reason = "sorted", "accepted"
                trace += ["POSITION_CHUTE", "OPEN_GATE", "CLOSE_GATE", "RETURN_HOME"]
            trace += ["WAIT_CLEAR"] if status == "sorted" else ["HOLD_GATE_CLOSED", "WAIT_CLEAR"]
        return {
            "schema_version": 1, "event_id": str(uuid4()),
            "device_id": "btu-simulator", "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "simulation", "category": category, "score": score,
            "model_version": "manual-simulation-v1", "status": status,
            "reason": reason, "target_bin": target, "trace": trace,
            "bins": self.snapshot()["bins"],
        }

    def snapshot(self):
        return {
            "source": "simulation", "awaiting_clear": self.awaiting_clear,
            "score_threshold": self.score_threshold, "full_threshold": self.full_threshold,
            "bins": [{"category": key, "label": LABELS[key], "fill_pct": value.fill_pct,
                      "sensor_ok": value.sensor_ok} for key, value in self.bins.items()],
        }
