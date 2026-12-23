"""Camera analysis and retained history. Actuator control removed by user request."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import sys
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen
import uuid

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
DEFAULT_STORE = PROJECT_ROOT / "data" / "auto_sort_runs"

# Kullanıcının kesin kutu eşlemesi:
# 1: Kağıt, 2: Plastik, 3: Cam, 4: Metal, 5: Diğer
CATEGORY_TO_BIN: dict[str, int] = {
    "paper": 1,
    "plastic": 2,
    "glass": 3,
    "metal": 4,
    "other": 5,
}

BIN_DEFINITIONS: list[dict] = [
    {"bin": 1, "category": "paper", "label": "Kağıt", "color": "#f59e0b"},
    {"bin": 2, "category": "plastic", "label": "Plastik", "color": "#3b82f6"},
    {"bin": 3, "category": "glass", "label": "Cam", "color": "#10b981"},
    {"bin": 4, "category": "metal", "label": "Metal", "color": "#a855f7"},
    {"bin": 5, "category": "other", "label": "Diğer", "color": "#64748b"},
]

LABELS_TR: dict[str, str] = {b["category"]: b["label"] for b in BIN_DEFINITIONS}
BIN_TO_CATEGORY: dict[int, str] = {b["bin"]: b["category"] for b in BIN_DEFINITIONS}


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class HttpJsonClient:
    """Small injectable HTTP client for calling local camera and servo services."""

    def get_json(self, url: str, timeout: float = 1.5, headers: dict | None = None) -> dict:
        req = Request(url, headers=headers or {}, method="GET")
        with urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def post_json(self, url: str, payload: dict, timeout: float = 30.0, headers: dict | None = None) -> dict:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req_headers = {"Content-Type": "application/json; charset=utf-8"}
        if headers:
            req_headers.update(headers)
        req = Request(
            url,
            data=body,
            headers=req_headers,
            method="POST",
        )
        try:
            with urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="ignore")
            try:
                parsed = json.loads(raw)
                msg = parsed.get("error") or raw
            except ValueError:
                msg = raw or str(exc)
            raise RuntimeError(f"HTTP {exc.code}: {msg}") from exc
        except URLError as exc:
            raise RuntimeError(f"Servis erişilemedi ({url}): {exc.reason}") from exc

    def get_bytes(self, url: str, timeout: float = 4.0) -> tuple[bytes, str]:
        req = Request(url, method="GET")
        with urlopen(req, timeout=timeout) as resp:
            ctype = resp.headers.get("Content-Type", "image/jpeg")
            return resp.read(), ctype


class SortRunStore:
    """Durable SQLite storage for automated recognition & sorting runs."""

    def __init__(self, folder: Path):
        self.folder = Path(folder).resolve()
        self.folder.mkdir(parents=True, exist_ok=True)
        self.db_path = self.folder / "runs.sqlite3"
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sort_runs (
                    run_id TEXT PRIMARY KEY,
                    recorded_at TEXT NOT NULL,
                    capture_id TEXT,
                    expected TEXT,
                    predicted_category TEXT,
                    predicted_label TEXT,
                    score REAL,
                    decision TEXT,
                    model_version TEXT,
                    scores_json TEXT,
                    target_bin INTEGER,
                    target_angle INTEGER,
                    actuated INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    error TEXT,
                    inference_ms REAL,
                    camera_ms REAL,
                    chute_ms REAL,
                    lid_ms REAL,
                    total_ms REAL
                )
                """
            )

    def save(self, record: dict) -> None:
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO sort_runs (
                    run_id, recorded_at, capture_id, expected,
                    predicted_category, predicted_label, score, decision,
                    model_version, scores_json, target_bin, target_angle,
                    actuated, status, error,
                    inference_ms, camera_ms, chute_ms, lid_ms, total_ms
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["run_id"],
                    record["recorded_at"],
                    record.get("capture_id"),
                    record.get("expected"),
                    record.get("predicted_category"),
                    record.get("predicted_label"),
                    record.get("score"),
                    record.get("decision"),
                    record.get("model_version"),
                    json.dumps(record.get("scores") or {}, ensure_ascii=False),
                    record.get("target_bin"),
                    record.get("target_angle"),
                    1 if record.get("actuated") else 0,
                    record["status"],
                    record.get("error") or "",
                    record.get("inference_ms"),
                    record.get("camera_ms"),
                    record.get("chute_ms"),
                    record.get("lid_ms"),
                    record.get("total_ms"),
                ),
            )

    def recent(self, limit: int = 30) -> list[dict]:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM sort_runs ORDER BY recorded_at DESC LIMIT ?",
                (int(limit),),
            ).fetchall()
        out = []
        for r in rows:
            item = dict(r)
            item["actuated"] = bool(item["actuated"])
            try:
                item["scores"] = json.loads(item.pop("scores_json") or "{}")
            except ValueError:
                item["scores"] = {}
            out.append(item)
        return out

    def summary(self) -> dict:
        with closing(sqlite3.connect(self.db_path)) as conn:
            total = conn.execute("SELECT COUNT(*) FROM sort_runs").fetchone()[0]
            completed = conn.execute(
                "SELECT COUNT(*) FROM sort_runs WHERE status = 'completed'"
            ).fetchone()[0]
            analyze_only = conn.execute(
                "SELECT COUNT(*) FROM sort_runs WHERE status = 'analyze_only'"
            ).fetchone()[0]
            failed = conn.execute(
                "SELECT COUNT(*) FROM sort_runs WHERE status IN ('error', 'aborted')"
            ).fetchone()[0]
            avgs = conn.execute(
                """
                SELECT AVG(score), AVG(inference_ms), AVG(total_ms)
                FROM sort_runs
                WHERE predicted_category IS NOT NULL
                """
            ).fetchone()
            bin_rows = conn.execute(
                """
                SELECT target_bin, COUNT(*)
                FROM sort_runs
                WHERE status = 'completed' AND target_bin IS NOT NULL
                GROUP BY target_bin
                """
            ).fetchall()
            labeled = conn.execute(
                """
                SELECT COUNT(*),
                       SUM(CASE WHEN expected = predicted_category THEN 1 ELSE 0 END)
                FROM sort_runs
                WHERE expected IS NOT NULL AND expected != '' AND predicted_category IS NOT NULL
                """
            ).fetchone()

        per_bin = {str(i): 0 for i in range(1, 6)}
        for b_num, count in bin_rows:
            per_bin[str(b_num)] = int(count)

        labeled_total = int(labeled[0] or 0)
        labeled_correct = int(labeled[1] or 0)

        return {
            "total_runs": int(total),
            "completed_runs": int(completed),
            "analyze_only_runs": int(analyze_only),
            "failed_runs": int(failed),
            "avg_score": round(float(avgs[0]), 4) if avgs[0] is not None else None,
            "avg_inference_ms": round(float(avgs[1]), 1) if avgs[1] is not None else None,
            "avg_total_ms": round(float(avgs[2]), 0) if avgs[2] is not None else None,
            "per_bin_counts": per_bin,
            "labeled_total": labeled_total,
            "labeled_correct": labeled_correct,
            "labeled_accuracy": round(labeled_correct / labeled_total, 4) if labeled_total else None,
        }


class AutoSortOrchestrator:
    """Preserves camera analysis and history without actuator access."""

    def __init__(
        self,
        store: SortRunStore,
        camera_url: str = "http://127.0.0.1:8890",
        servo_url: str = "http://127.0.0.1:8897",
        api_url: str | None = None,
        api_device_id: str = "btu-presentation",
        api_device_key: str = "local-presentation-demo",
        http_client: HttpJsonClient | None = None,
    ):
        self.store = store
        self.camera_url = camera_url.rstrip("/")
        self.servo_url = servo_url.rstrip("/")
        self.api_url = api_url.rstrip("/") if api_url else None
        self.api_device_id = api_device_id
        self.api_device_key = api_device_key
        self.http = http_client or HttpJsonClient()

        self._lock = threading.Lock()
        self._running = False
        self._abort_requested = False
        self._cached_servo_state: dict = {}
        self._cached_camera_health: dict = {}
        self._cached_api_health: dict = {}
        self._last_health_check = 0.0
        self._last_telemetry_sync: dict[str, float] = {}
        # Sensör durumları (0: Giriş, 1..5: Kutu 1..5) — 24 cm boş referans, <=4 cm 3 ardışık okumada uyarı
        self._sensor_states: dict[str, dict] = {}
        self._warn_streaks: dict[str, tuple[int, int]] = {}  # (low_streak, high_streak)
        # 6. Giriş sensörü (P13/P34) otomatik tetikleme ayarları (varsayılan açık)
        self.entry_auto_enabled = True
        self.entry_threshold_cm = 23.0
        self._entry_hit_streak = 0
        self._entry_armed = True
        self._entry_cooldown_until = 0.0
        self.active_run: dict = {
            "phase": "idle",
            "message": "Hazır — Çek, Tanı ve Otomatik Ayır komutunu bekliyor.",
        }

    def is_running(self) -> bool:
        with self._lock:
            return self._running

    def refresh_health(self, force: bool = False) -> dict:
        now = time.monotonic()
        # Avoid polling servo serial state mid-run while wait_complete holds the serial lock.
        if not force and (self.is_running() or (now - self._last_health_check < 1.2)):
            return self._build_health_snapshot()

        cam_info = {"ok": False}
        try:
            data = self.http.get_json(f"{self.camera_url}/health", timeout=1.2)
            cam_info = {
                "ok": True,
                "serial_port": data.get("serial_port", "COM5"),
                "test_mode": bool(data.get("test_mode", False)),
            }
        except Exception as exc:
            cam_info = {"ok": False, "error": str(exc)}

        servo_info: dict = {"ok": False}
        try:
            sdata = self.http.get_json(f"{self.servo_url}/api/state", timeout=1.5)
            st = sdata.get("status") or {}
            if st.get("sensors"):
                self._ingest_firmware_sensors(st["sensors"])
            cfg = sdata.get("cfg") or {}
            bins_live = st.get("bins") or cfg.get("bins") or [25, 50, 80, 120, 150]
            servo_info = {
                "ok": True,
                "connected": bool(sdata.get("connected")),
                "fw_ready": bool(sdata.get("fw_ready")),
                "port": sdata.get("port", "COM8"),
                "transport": sdata.get("transport", "usb"),
                "chute_pin": 25,
                "lid_pin": cfg.get("pin", 26),
                "lid_closed": cfg.get("closed_angle", 60),
                "lid_open": cfg.get("open_angle", 110),
                "lid_hold_ms": cfg.get("hold_ms", 3000),
                "bins": bins_live,
                "active_bin": st.get("active_bin"),
                "chute_angle": st.get("angle"),
                "state": st.get("state", ""),
            }
        except Exception as exc:
            servo_info = {"ok": False, "error": str(exc)}

        api_info: dict = {"ok": False}
        if self.api_url:
            try:
                ah = self.http.get_json(f"{self.api_url}/health", timeout=1.2)
                api_info = {
                    "ok": ah.get("status") == "ok",
                    "storage": ah.get("storage", "unknown"),
                    "mode": ah.get("mode", "unknown"),
                    "url": self.api_url,
                }
            except Exception as exc:
                api_info = {"ok": False, "error": str(exc), "url": self.api_url}

        with self._lock:
            self._cached_camera_health = cam_info
            self._cached_servo_state = servo_info
            self._cached_api_health = api_info
            self._last_health_check = now
        return self._build_health_snapshot()

    def _build_health_snapshot(self) -> dict:
        with self._lock:
            cam = dict(self._cached_camera_health)
            srv = dict(self._cached_servo_state)
            api = dict(self._cached_api_health)
        bins_angles = srv.get("bins") or [25, 50, 80, 120, 150]
        enriched_bins = []
        for idx, bdef in enumerate(BIN_DEFINITIONS):
            angle = bins_angles[idx] if idx < len(bins_angles) else 90
            enriched_bins.append({**bdef, "angle": angle})
        return {"camera": cam, "servo": srv, "api": api, "bins": enriched_bins}

    def get_state(self) -> dict:
        snapshot = self.refresh_health(force=False)
        with self._lock:
            active = json.loads(json.dumps(self.active_run))
            running = self._running
            sensors = json.loads(json.dumps(self._sensor_states))
        try:
            from ml.hopper_engine import get_hopper_status
            hopper_info = get_hopper_status()
        except Exception:
            hopper_info = {"ready": False, "empty_ref_ready": False}
        return {
            "running": running,
            "health": snapshot,
            "sensors": sensors,
            "hopper": hopper_info,
            "entry_auto": {
                "enabled": self.entry_auto_enabled,
                "threshold_cm": self.entry_threshold_cm,
                "armed": self._entry_armed,
                "streak": self._entry_hit_streak,
            },
            "active_run": active,
            "summary": self.store.summary(),
            "recent": self.store.recent(30),
        }

    def _ingest_firmware_sensors(self, raw_sensors: dict) -> dict:
        EMPTY_CM = 24.0
        WARN_CM = 8.0
        now_iso = _utc_now_iso()
        with self._lock:
            for key, item in (raw_sensors or {}).items():
                s_key = str(key)
                prev_seq = (self._sensor_states.get(s_key) or {}).get("seq")
                new_seq = item.get("seq")
                valid = bool(item.get("valid"))
                cm = float(item["cm"]) if (valid and item.get("cm") is not None) else None
                echo_us = int(item.get("echo_us") or 0)

                low_s, high_s = self._warn_streaks.get(s_key, (0, 0))
                prev_warn = bool((self._sensor_states.get(s_key) or {}).get("warning", False))
                warning = prev_warn

                if new_seq != prev_seq:
                    if valid and cm is not None:
                        if cm <= WARN_CM:
                            low_s += 1
                            high_s = 0
                            if low_s >= 3:
                                warning = True
                        else:
                            high_s += 1
                            low_s = 0
                            if high_s >= 3:
                                warning = False
                        self._warn_streaks[s_key] = (low_s, high_s)

                fill_pct = (
                    round(max(0.0, min(100.0, (EMPTY_CM - cm) / EMPTY_CM * 100.0)), 1)
                    if (valid and cm is not None)
                    else None
                )
                self._sensor_states[s_key] = {
                    "sensor": int(s_key),
                    "valid": valid,
                    "distance_cm": round(cm, 1) if cm is not None else None,
                    "echo_us": echo_us,
                    "fill_pct": fill_pct,
                    "warning": warning if valid else prev_warn,
                    "status": "ok" if valid else "no_echo",
                    "seq": new_seq,
                    "updated_at": now_iso if new_seq != prev_seq else (self._sensor_states.get(s_key) or {}).get("updated_at", now_iso),
                }
            return json.loads(json.dumps(self._sensor_states))

    def _forward_telemetry_batch(self, sensor_snapshot: dict, run_async: bool = True) -> None:
        if not self.api_url:
            return
        now_mono = time.monotonic()
        now_iso = _utc_now_iso()
        payloads: list[dict] = []
        with self._lock:
            for b_num, cat in BIN_TO_CATEGORY.items():
                s = sensor_snapshot.get(str(b_num))
                if not s:
                    continue
                if now_mono - self._last_telemetry_sync.get(cat, 0.0) < 3.2:
                    continue
                self._last_telemetry_sync[cat] = now_mono
                ok = bool(s.get("valid")) and s.get("distance_cm") is not None and s.get("fill_pct") is not None
                payloads.append(
                    {
                        "measurement_id": str(uuid.uuid4()),
                        "device_id": self.api_device_id,
                        "schema_version": 1,
                        "source": "hardware",
                        "timestamp": now_iso,
                        "category": cat,
                        "sensor_ok": ok,
                        "distance_cm": float(s["distance_cm"]) if ok else None,
                        "fill_pct": float(s["fill_pct"]) if ok else None,
                    }
                )
        if not payloads:
            return

        def _send() -> None:
            hdr = {"X-Device-Key": self.api_device_key}
            for item in payloads:
                try:
                    self.http.post_json(f"{self.api_url}/api/v1/telemetry", item, timeout=2.0, headers=hdr)
                except Exception:
                    break

        if run_async:
            threading.Thread(target=_send, daemon=True).start()
        else:
            _send()

    def _forward_event(self, record: dict) -> bool:
        if not self.api_url or not record.get("actuated"):
            return False
        st = record.get("status")
        cat = record.get("predicted_category")
        score = record.get("score")
        model_ver = record.get("model_version") or "btu-v5"
        if st == "completed" and cat in CATEGORY_TO_BIN and score is not None:
            payload = {
                "event_id": str(record["run_id"]),
                "device_id": self.api_device_id,
                "schema_version": 1,
                "source": "hardware",
                "timestamp": record.get("recorded_at") or _utc_now_iso(),
                "category": cat,
                "score": max(0.0, min(1.0, float(score))),
                "model_version": str(model_ver)[:100],
                "status": "sorted",
                "reason": "accepted",
                "target_bin": cat,
            }
        elif st == "blocked":
            payload = {
                "event_id": str(record["run_id"]),
                "device_id": self.api_device_id,
                "schema_version": 1,
                "source": "hardware",
                "timestamp": record.get("recorded_at") or _utc_now_iso(),
                "category": cat if cat in CATEGORY_TO_BIN else None,
                "score": max(0.0, min(1.0, float(score))) if score is not None else None,
                "model_version": str(model_ver)[:100] if model_ver else None,
                "status": "blocked",
                "reason": str(record.get("reason") or "bin_full")[:40],
                "target_bin": None,
            }
        elif st == "error":
            payload = {
                "event_id": str(record["run_id"]),
                "device_id": self.api_device_id,
                "schema_version": 1,
                "source": "hardware",
                "timestamp": record.get("recorded_at") or _utc_now_iso(),
                "category": cat if cat in CATEGORY_TO_BIN else None,
                "score": max(0.0, min(1.0, float(score))) if score is not None else None,
                "model_version": str(model_ver)[:100] if model_ver else None,
                "status": "error",
                "reason": "hardware_error",
                "target_bin": None,
            }
        else:
            return False
        try:
            self.http.post_json(
                f"{self.api_url}/api/v1/events",
                payload,
                timeout=3.0,
                headers={"X-Device-Key": self.api_device_key},
            )
            return True
        except Exception:
            return False

    def sync_history_to_api(self, limit: int = 200) -> int:
        if not self.api_url:
            return 0
        synced = 0
        for row in reversed(self.store.recent(limit)):
            if self._forward_event(row):
                synced += 1
        return synced

    def measure_sensors(self, mask: int) -> dict:
        if mask <= 0 or mask > 63:
            raise ValueError("Geçersiz sensör maskesi (1..63).")
        if self.is_running():
            with self._lock:
                snap = json.loads(json.dumps(self._sensor_states))
            return {"ok": False, "busy": True, "sensors": snap}
        res = self.http.post_json(
            "http://127.0.0.1:8897/api/command",
            {"cmd": f"MEASURESET {int(mask)}", "wait_complete": True},
            timeout=10.0,
        )
        if not res.get("ok", False):
            return {"ok": False, "error": res.get("error") or "Sensör ölçümü alınamadı."}
        raw_sensors = (res.get("status") or {}).get("sensors") or {}
        states = self._ingest_firmware_sensors(raw_sensors)
        self._forward_telemetry_batch(states, run_async=True)
        return {"ok": True, "sensors": states}

    def set_entry_auto(self, enabled: bool, threshold_cm: float | None = None) -> dict:
        with self._lock:
            self.entry_auto_enabled = bool(enabled)
            if threshold_cm is not None:
                self.entry_threshold_cm = max(3.0, min(60.0, float(threshold_cm)))
            self._entry_hit_streak = 0
            self._entry_armed = True
            return {
                "ok": True,
                "enabled": self.entry_auto_enabled,
                "threshold_cm": self.entry_threshold_cm,
            }

    def poll_entry_sensor_once(self, settle_delay_s: float = 0.35, run_sync: bool = False) -> dict:
        if not self.entry_auto_enabled or self.is_running() or time.monotonic() < self._entry_cooldown_until:
            return {"triggered": False}
        mres = self.measure_sensors(1)  # bit 0 -> Giriş sensörü (P13/P34)
        if not mres.get("ok"):
            return {"triggered": False, "error": mres.get("error")}
        s0 = (mres.get("sensors") or {}).get("0") or {}
        valid = bool(s0.get("valid"))
        cm = s0.get("distance_cm")
        if valid and cm is not None and float(cm) <= self.entry_threshold_cm:
            if self._entry_armed:
                self._entry_armed = False
                self._entry_hit_streak = 0
                self._entry_cooldown_until = time.monotonic() + 3.0
                if settle_delay_s > 0:
                    time.sleep(settle_delay_s)
                self._update_active(
                    phase="capturing",
                    message=f"6. Giriş sensörü nesne algıladı ({cm} cm ≤ {self.entry_threshold_cm} cm) → Otomatik ayırma başlıyor...",
                )
                self.start_run(actuate=True, flash_capture=True, run_sync=run_sync)
                return {"triggered": True, "distance_cm": cm}
            return {"triggered": False, "distance_cm": cm}
        self._entry_hit_streak = 0
        self._entry_armed = True
        return {"triggered": False, "distance_cm": cm}

    def stop_all(self) -> dict:
        with self._lock:
            self._abort_requested = True
        try:
            self.http.post_json("http://127.0.0.1:8897/api/command", {"cmd": "STOP", "wait_complete": False}, timeout=3.0)
            return {"ok": True, "motion_available": True}
        except Exception as exc:
            return {"ok": True, "motion_available": False, "warning": str(exc)}

    def start_run(
        self,
        *,
        actuate: bool = True,
        flash_capture: bool = True,
        expected: str | None = None,
        run_sync: bool = False,
    ) -> dict:
        if expected is not None and expected != "" and expected not in CATEGORY_TO_BIN:
            raise ValueError("Geçersiz beklenen malzeme etiketi.")
        expected_clean = expected if expected else None

        with self._lock:
            if self._running:
                raise RuntimeError("Şu anda devam eden bir çekim/ayırma işlemi var.")
            self._running = True
            self._abort_requested = False
            run_id = str(uuid.uuid4())
            self.active_run = {
                "run_id": run_id,
                "started_at": _utc_now_iso(),
                "actuated": bool(actuate),
                "flash_capture": bool(flash_capture),
                "expected": expected_clean,
                "phase": "capturing",
                "message": "Adım 1/3: ESP32-CAM fotoğraf çekiyor ve hazne modeli analiz ediyor..."
                if actuate
                else "ESP32-CAM fotoğraf çekiyor ve hazne modeli analiz ediyor (motorsuz kip)...",
                "capture_id": None,
                "prediction": None,
                "target_bin": None,
                "target_label": None,
                "target_angle": None,
                "camera_ms": None,
                "chute_ms": None,
                "lid_ms": None,
                "total_ms": None,
                "error": None,
            }

        if run_sync:
            self._execute_run(run_id, actuate=actuate, flash_capture=flash_capture, expected=expected_clean)
        else:
            worker = threading.Thread(
                target=self._execute_run,
                kwargs={
                    "run_id": run_id,
                    "actuate": actuate,
                    "flash_capture": flash_capture,
                    "expected": expected_clean,
                },
                daemon=True,
            )
            worker.start()

        with self._lock:
            return json.loads(json.dumps(self.active_run))

    def _update_active(self, **fields) -> None:
        with self._lock:
            self.active_run.update(fields)

    def _is_aborted(self) -> bool:
        with self._lock:
            return self._abort_requested

    def _ensure_servo_live(self) -> list[int]:
        raise RuntimeError("Servo servisi kaldırıldı; bu uç kullanılamaz. Bağımsız sensör ekranı 8891 adresindedir.")

    def _execute_run(
        self,
        run_id: str,
        *,
        actuate: bool,
        flash_capture: bool,
        expected: str | None,
    ) -> None:
        t_start = time.perf_counter()
        record: dict = {
            "run_id": run_id,
            "recorded_at": _utc_now_iso(),
            "expected": expected,
            "actuated": bool(actuate),
            "status": "error",
            "error": "",
        }
        try:
            snap = self.refresh_health(force=False)
            bins_angles = (snap.get("servo") or {}).get("bins") or [25, 50, 80, 120, 150]
            # 1. Kamera çekimi + v5 model analizi
            t_cam0 = time.perf_counter()
            cam_payload: dict = {
                "flash_capture": bool(flash_capture),
                "color_filter": False,
                "color_mode": "raw",
            }
            if expected:
                cam_payload["expected"] = expected

            cap = self.http.post_json(f"{self.camera_url}/capture", cam_payload, timeout=25.0)
            camera_ms = round((time.perf_counter() - t_cam0) * 1000.0, 1)

            capture_id = cap.get("id")
            pred = cap.get("prediction") or {}
            if not pred.get("hopper_engine") and capture_id:
                local_jpg = PROJECT_ROOT / "data" / "camera_trials" / f"{capture_id}.jpg"
                if local_jpg.is_file():
                    try:
                        from ml.hopper_engine import get_global_hopper_engine
                        h_pred = get_global_hopper_engine().predict(local_jpg)
                        if h_pred is not None:
                            pred = h_pred
                    except Exception:
                        pass

            if pred.get("hopper_empty"):
                inference_ms = round(float(pred.get("inference_ms_pc", 0.0)), 1)
                total_ms = round((time.perf_counter() - t_start) * 1000.0, 1)
                record.update(
                    {
                        "capture_id": capture_id,
                        "predicted_category": None,
                        "predicted_label": "Hazne Boş",
                        "score": 0.0,
                        "decision": "empty",
                        "model_version": pred.get("model_version", ""),
                        "scores": pred.get("scores") or {},
                        "target_bin": None,
                        "target_angle": None,
                        "inference_ms": inference_ms,
                        "camera_ms": camera_ms,
                        "total_ms": total_ms,
                    }
                )
                self._update_active(
                    capture_id=capture_id,
                    prediction=pred,
                    target_bin=None,
                    target_label="Hazne Boş",
                    target_angle=None,
                    camera_ms=camera_ms,
                    inference_ms=inference_ms,
                )
                with self._lock:
                    self._entry_armed = True
                if not actuate:
                    record["status"] = "analyze_only"
                    self._update_active(
                        phase="completed",
                        message="Analiz tamamlandı (motorsuz): Hazne Boş — nesne algılanmadı.",
                        total_ms=total_ms,
                    )
                else:
                    record["status"] = "blocked"
                    record["reason"] = "empty_hopper"
                    record["error"] = "Hazne boş algılandı."
                    self._update_active(
                        phase="error",
                        message="Durduruldu: Hazne boş algılandı — kanal ve kapak çalıştırılmadı.",
                        error=record["error"],
                        total_ms=total_ms,
                    )
                self.store.save(record)
                return

            category = pred.get("category")
            if category not in CATEGORY_TO_BIN:
                raise RuntimeError(f"Model geçersiz bir sınıf döndürdü: {category!r}")

            target_bin = CATEGORY_TO_BIN[category]
            target_label = LABELS_TR[category]
            target_angle = bins_angles[target_bin - 1] if len(bins_angles) >= target_bin else 90
            score = float(pred.get("score", 0.0))
            inference_ms = round(float(pred.get("inference_ms_pc", 0.0)), 1)

            record.update(
                {
                    "capture_id": capture_id,
                    "predicted_category": category,
                    "predicted_label": target_label,
                    "score": score,
                    "decision": pred.get("decision", ""),
                    "model_version": pred.get("model_version", ""),
                    "scores": pred.get("scores") or {},
                    "target_bin": target_bin,
                    "target_angle": target_angle,
                    "inference_ms": inference_ms,
                    "camera_ms": camera_ms,
                }
            )

            self._update_active(
                capture_id=capture_id,
                prediction=pred,
                target_bin=target_bin,
                target_label=target_label,
                target_angle=target_angle,
                camera_ms=camera_ms,
                inference_ms=inference_ms,
            )

            if self._is_aborted():
                record["status"] = "aborted"
                record["error"] = "Kullanıcı tarafından durduruldu."
                record["total_ms"] = round((time.perf_counter() - t_start) * 1000.0, 1)
                self._update_active(
                    phase="aborted",
                    message="İşlem kamera analizinden sonra durduruldu; motor hareket ettirilmedi.",
                    total_ms=record["total_ms"],
                )
                self.store.save(record)
                return

            if not actuate:
                total_ms = round((time.perf_counter() - t_start) * 1000.0, 1)
                record["status"] = "analyze_only"
                record["total_ms"] = total_ms
                self._update_active(
                    phase="completed",
                    message=(
                        f"Analiz tamamlandı (motorsuz): {target_label} (%{score * 100:.1f}) "
                        f"→ Hedef Kutu {target_bin} ({target_angle}°)"
                    ),
                    total_ms=total_ms,
                )
                self.store.save(record)
                return

            if pred.get("hopper_uncertain"):
                total_ms = round((time.perf_counter() - t_start) * 1000.0, 1)
                record["status"] = "blocked"
                record["reason"] = "low_confidence"
                record["error"] = f"Belirsiz tahmin: {target_label} (%{score * 100:.1f})."
                record["total_ms"] = total_ms
                with self._lock:
                    self._entry_armed = True
                self._update_active(
                    phase="error",
                    message=(
                        f"Durduruldu: Belirsiz tahmin ({target_label} %{score * 100:.1f}) — "
                        "yanlış kutuya atmamak için yeniden çekim bekleniyor."
                    ),
                    error=record["error"],
                    total_ms=total_ms,
                )
                self.store.save(record)
                self._forward_event(record)
                return

            # Doluluk kontrolü: Hedef kutuda aktif <= 4 cm (3 ardışık okuma) doluluk uyarısı varsa engelle
            with self._lock:
                target_sens = dict(self._sensor_states.get(str(target_bin)) or {})
            if target_sens.get("warning"):
                total_ms = round((time.perf_counter() - t_start) * 1000.0, 1)
                record["status"] = "blocked"
                record["reason"] = "bin_full"
                record["error"] = f"Kutu {target_bin} ({target_label}) dolu ({target_sens.get('distance_cm')} cm ≤ 8 cm)."
                record["total_ms"] = total_ms
                self._update_active(
                    phase="error",
                    message=f"Engellendi: Kutu {target_bin} ({target_label}) dolu! Kanal ve kapak çalıştırılmadı.",
                    error=record["error"],
                    total_ms=total_ms,
                )
                self.store.save(record)
                self._forward_event(record)
                return

            # 2. Kanal servosunu ilgili kutuya yönlendir (8897 tek COM8 sahibi üzerinden)
            self._update_active(
                phase="rotating_chute",
                message=f"Tanındı: {target_label} (%{score * 100:.1f}) → Kanal Kutu {target_bin} ({target_angle}°) konumuna dönüyor...",
            )
            t_chute0 = time.perf_counter()
            try:
                chute_res = self.http.post_json(
                    f"{self.servo_url}/api/command",
                    {"cmd": f"BIN {target_bin}", "wait_complete": True},
                    timeout=15.0,
                )
                if not chute_res.get("ok", True):
                    raise RuntimeError(chute_res.get("error") or "Kanal servosu yanıt vermedi.")
            except Exception:
                # Kamera flaşı sonrası COM8 USB tutamacı bayatladıysa 1 kez yeniden bağlanıp tekrar dene
                self.http.post_json(f"{self.servo_url}/api/connect", {"port": "COM8"}, timeout=8.0)
                chute_res = self.http.post_json(
                    f"{self.servo_url}/api/command",
                    {"cmd": f"BIN {target_bin}", "wait_complete": True},
                    timeout=15.0,
                )
                if not chute_res.get("ok", True):
                    raise RuntimeError(chute_res.get("error") or "Kanal servosu yanıt vermedi.")
            chute_ms = round((time.perf_counter() - t_chute0) * 1000.0, 1)
            record["chute_ms"] = chute_ms
            self._update_active(chute_ms=chute_ms)

            if self._is_aborted():
                raise RuntimeError("İşlem kanal hareketinden sonra kullanıcı tarafından durduruldu.")

            # 3. Kapak servosunu aç, 3 sn bekle, kapat (ve kapalı tutmaya devam et)
            self._update_active(
                phase="cycling_lid",
                message=f"Kanal Kutu {target_bin} ({target_angle}°) hizalandı → Kapak açılıyor, 3 sn bekleniyor ve kapanıyor...",
            )
            t_lid0 = time.perf_counter()
            lid_res = self.http.post_json(
                f"{self.servo_url}/api/command",
                {"cmd": "LID1CYCLE", "wait_complete": True},
                timeout=22.0,
            )
            if not lid_res.get("ok", True):
                raise RuntimeError(lid_res.get("error") or "Kapak servosu yanıt vermedi.")
            lid_ms = round((time.perf_counter() - t_lid0) * 1000.0, 1)
            record["lid_ms"] = lid_ms
            self._update_active(lid_ms=lid_ms)

            total_ms = round((time.perf_counter() - t_start) * 1000.0, 1)
            record["status"] = "completed"
            record["total_ms"] = total_ms
            self._update_active(
                phase="completed",
                message=(
                    f"Tamamlandı: {target_label} (%{score * 100:.1f}) → "
                    f"Kutu {target_bin} ({target_angle}°) ayrıldı ({total_ms / 1000.0:.2f} sn)"
                ),
                total_ms=total_ms,
            )
            self.store.save(record)
            self._forward_event(record)
            return

        except Exception as exc:
            total_ms = round((time.perf_counter() - t_start) * 1000.0, 1)
            err_msg = str(exc)
            record["status"] = "aborted" if self._is_aborted() else "error"
            record["error"] = err_msg
            record["total_ms"] = total_ms
            self._update_active(
                phase="error",
                message=f"Hata: {err_msg}",
                error=err_msg,
                total_ms=total_ms,
            )
            self.store.save(record)
            if record["status"] == "error":
                self._forward_event(record)
        finally:
            with self._lock:
                self._running = False

    def reconnect_servo(self, port: str = "COM8") -> dict:
        res = self.http.post_json("http://127.0.0.1:8897/api/connect", {"port": port}, timeout=8.0)
        self.refresh_health(force=True)
        return res

    def capture_empty_reference(self, flash_capture: bool = True) -> dict:
        if self.is_running():
            raise RuntimeError("Devam eden bir işlem varken boş hazne referansı alınamaz.")
        from io import BytesIO
        from PIL import Image
        from ml.hopper_engine import save_empty_reference, get_hopper_status

        cap = self.http.post_json(
            f"{self.camera_url}/capture",
            {"flash_capture": bool(flash_capture), "color_filter": False, "color_mode": "raw"},
            timeout=25.0,
        )
        capture_id = cap.get("id")
        local_jpg = PROJECT_ROOT / "data" / "camera_trials" / f"{capture_id}.jpg"
        if local_jpg.is_file():
            meta = save_empty_reference(local_jpg)
        else:
            img_bytes, _ = self.http.get_bytes(f"{self.camera_url}/image?id={capture_id}&filtered=0")
            meta = save_empty_reference(Image.open(BytesIO(img_bytes)))
        return {"ok": True, "capture_id": capture_id, "empty_meta": meta, "hopper": get_hopper_status()}

    def train_hopper(self, since_date: str = "2026-12-13") -> dict:
        if self.is_running():
            raise RuntimeError("Devam eden bir çekim varken eğitim başlatılamaz.")
        from ml.hopper_engine import train_hopper_model, get_hopper_status

        meta = train_hopper_model(since_date=since_date)
        return {"ok": True, "meta": meta, "hopper": get_hopper_status()}

    def manual_bin_move(self, bin_num: int, cycle_lid: bool = False) -> dict:
        res = self.http.post_json(
            "http://127.0.0.1:8897/api/command",
            {"cmd": f"BIN {int(bin_num)}", "wait_complete": True},
            timeout=15.0,
        )
        if cycle_lid:
            self.http.post_json(
                "http://127.0.0.1:8897/api/command",
                {"cmd": "LID1CYCLE", "wait_complete": True},
                timeout=22.0,
            )
        self.refresh_health(force=True)
        return res

    def capture_empty_reference(self, flash_capture: bool = True) -> dict:
        if self.is_running():
            raise RuntimeError("Devam eden bir işlem varken boş hazne referansı alınamaz.")
        from io import BytesIO
        from PIL import Image
        from ml.hopper_engine import save_empty_reference, get_hopper_status

        cap = self.http.post_json(
            f"{self.camera_url}/capture",
            {"flash_capture": bool(flash_capture), "color_filter": False, "color_mode": "raw"},
            timeout=25.0,
        )
        capture_id = cap.get("id")
        local_jpg = PROJECT_ROOT / "data" / "camera_trials" / f"{capture_id}.jpg"
        if local_jpg.is_file():
            meta = save_empty_reference(local_jpg)
        else:
            img_bytes, _ = self.http.get_bytes(f"{self.camera_url}/image?id={capture_id}&filtered=0")
            meta = save_empty_reference(Image.open(BytesIO(img_bytes)))
        return {"ok": True, "capture_id": capture_id, "empty_meta": meta, "hopper": get_hopper_status()}

    def train_hopper(self, since_date: str = "2026-12-13") -> dict:
        if self.is_running():
            raise RuntimeError("Devam eden bir çekim varken eğitim başlatılamaz.")
        from ml.hopper_engine import train_hopper_model, get_hopper_status

        meta = train_hopper_model(since_date=since_date)
        return {"ok": True, "meta": meta, "hopper": get_hopper_status()}


class AutoSortHttpServer(ThreadingHTTPServer):
    def __init__(self, addr: tuple[str, int], orchestrator: AutoSortOrchestrator):
        self.orchestrator = orchestrator
        super().__init__(addr, AutoSortRequestHandler)


class AutoSortRequestHandler(BaseHTTPRequestHandler):
    server: AutoSortHttpServer

    def log_message(self, fmt: str, *args) -> None:
        return

    def _send_json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlsplit(self.path)
        if parsed.path in ("/", "/index.html"):
            html = (BASE_DIR / "analiz.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if parsed.path in ("/baglanti", "/sema"):
            html = (BASE_DIR / "baglanti_semasi.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if parsed.path == "/api/state":
            self._send_json(200, self.server.orchestrator.get_state())
            return

        if parsed.path == "/api/health":
            self._send_json(200, self.server.orchestrator.refresh_health(force=True))
            return

        if parsed.path == "/api/image":
            qs = parse_qs(parsed.query)
            raw_id = qs.get("id", [""])[0]
            filtered = "1" if qs.get("filtered", ["0"])[0] == "1" else "0"
            try:
                valid_id = str(uuid.UUID(raw_id))
                query = urlencode({"id": valid_id, "filtered": filtered})
                img_bytes, ctype = self.server.orchestrator.http.get_bytes(
                    f"{self.server.orchestrator.camera_url}/image?{query}"
                )
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", "public, max-age=3600")
                self.send_header("Content-Length", str(len(img_bytes)))
                self.end_headers()
                self.wfile.write(img_bytes)
            except Exception:
                self._send_json(404, {"error": "Görüntü bulunamadı."})
            return

        self._send_json(404, {"error": " Bulunamadı."})

    def do_POST(self) -> None:
        parsed = urlsplit(self.path)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length)) if length > 0 else {}
        except ValueError:
            self._send_json(400, {"ok": False, "error": "Geçersiz JSON gövdesi."})
            return

        if parsed.path == "/api/run":
            try:
                started = self.server.orchestrator.start_run(
                    actuate=bool(body.get("actuate", True)),
                    flash_capture=bool(body.get("flash_capture", True)),
                    expected=body.get("expected"),
                )
                self._send_json(200, {"ok": True, "run": started})
            except ValueError as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
            except RuntimeError as exc:
                self._send_json(409, {"ok": False, "error": str(exc)})
            return

        if parsed.path == "/api/stop":
            res = self.server.orchestrator.stop_all()
            self._send_json(200 if res.get("ok") else 503, res)
            return

        if parsed.path == "/api/reconnect-servo":
            try:
                res = self.server.orchestrator.reconnect_servo(str(body.get("port") or "COM8"))
                self._send_json(200 if res.get("ok") else 503, res)
            except Exception as exc:
                self._send_json(503, {"ok": False, "error": str(exc)})
            return

        if parsed.path == "/api/manual-bin":
            try:
                res = self.server.orchestrator.manual_bin_move(
                    int(body.get("bin", 0)),
                    cycle_lid=bool(body.get("cycle_lid", False)),
                )
                self._send_json(200 if res.get("ok") else 503, res)
            except ValueError as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
            except RuntimeError as exc:
                self._send_json(409, {"ok": False, "error": str(exc)})
            return

        if parsed.path == "/api/measure":
            try:
                if "sensor" in body:
                    idx = int(body["sensor"])
                    if idx < 0 or idx > 5:
                        raise ValueError("Sensör numarası 0..5 arasında olmalıdır.")
                    mask = 1 << idx
                else:
                    mask = int(body.get("mask", 2))
                res = self.server.orchestrator.measure_sensors(mask)
                code = 200 if res.get("ok") or res.get("busy") else 503
                self._send_json(code, res)
            except ValueError as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
            except Exception as exc:
                self._send_json(503, {"ok": False, "error": str(exc)})
            return

        if parsed.path == "/api/entry-auto":
            try:
                enabled = bool(body.get("enabled", False))
                th = body.get("threshold_cm")
                res = self.server.orchestrator.set_entry_auto(
                    enabled,
                    float(th) if th is not None else None,
                )
                self._send_json(200, res)
            except Exception as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
            return

        if parsed.path == "/api/hopper/capture-empty":
            try:
                res = self.server.orchestrator.capture_empty_reference(
                    flash_capture=bool(body.get("flash_capture", True))
                )
                self._send_json(200, res)
            except RuntimeError as exc:
                self._send_json(409, {"ok": False, "error": str(exc)})
            except Exception as exc:
                self._send_json(503, {"ok": False, "error": str(exc)})
            return

        if parsed.path == "/api/hopper/train":
            try:
                since = str(body.get("since_date") or "2026-12-13")
                res = self.server.orchestrator.train_hopper(since_date=since)
                self._send_json(200, res)
            except RuntimeError as exc:
                self._send_json(409, {"ok": False, "error": str(exc)})
            except Exception as exc:
                self._send_json(503, {"ok": False, "error": str(exc)})
            return

        self._send_json(404, {"ok": False, "error": "Adres bulunamadı."})


def main() -> None:
    parser = argparse.ArgumentParser(description="BTU Otomatik Tanıma ve Ayırma Analiz Sunucusu")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8899)
    parser.add_argument("--camera-url", default="http://127.0.0.1:8890")
    parser.add_argument("--servo-url", default="http://127.0.0.1:8897")
    parser.add_argument("--api-url", default="http://127.0.0.1:8870")
    parser.add_argument("--api-device-id", default="btu-presentation")
    parser.add_argument("--api-device-key", default="local-presentation-demo")
    parser.add_argument("--store", type=Path, default=DEFAULT_STORE)
    parser.add_argument(
        "--no-entry-auto",
        action="store_true",
        help="6. giriş sensörü (P13/P34) otomatik başlatmayı başlangıçta kapalı tut",
    )
    args = parser.parse_args()

    store = SortRunStore(args.store)
    orchestrator = AutoSortOrchestrator(
        store=store,
        camera_url=args.camera_url,
        servo_url=args.servo_url,
        api_url=args.api_url or None,
        api_device_id=args.api_device_id,
        api_device_key=args.api_device_key,
    )
    if args.no_entry_auto:
        orchestrator.set_entry_auto(False)
    orchestrator.refresh_health(force=True)
    threading.Thread(target=orchestrator.sync_history_to_api, daemon=True, name="api-history-backfill").start()

    def _entry_watch() -> None:
        while True:
            try:
                if orchestrator.entry_auto_enabled:
                    orchestrator.poll_entry_sensor_once()
            except Exception:
                pass
            time.sleep(5.0)

    threading.Thread(target=_entry_watch, daemon=True, name="entry-sensor-watch").start()
    server = AutoSortHttpServer((args.host, args.port), orchestrator)
    print(f"BTU Otomatik Ayirma ve Analiz Paneli: http://{args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
