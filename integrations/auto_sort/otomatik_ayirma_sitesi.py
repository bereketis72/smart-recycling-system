"""BTU Otomatik Tanıma, Kanal Yönlendirme ve Kapak Ayırma Analiz Sunucusu (Port 8899).

Mevcut USB sahiplerine ikinci seri bağlantı açmaz:
- Kamera ve v5 INT8 model: http://127.0.0.1:8890
- SG90 döner kanal (GPIO25): http://127.0.0.1:8898
- MG995 hazne kapağı (GPIO26): http://127.0.0.1:8897
"""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen
import uuid

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]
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


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class HttpJsonClient:
    """Small injectable HTTP client for calling local camera and servo services."""

    def get_json(self, url: str, timeout: float = 1.5) -> dict:
        req = Request(url, method="GET")
        with urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def post_json(self, url: str, payload: dict, timeout: float = 30.0) -> dict:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = Request(
            url,
            data=body,
            headers={"Content-Type": "application/json; charset=utf-8"},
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
    """Coordinates Camera (8890) -> Chute SG90 (8898) -> Lid MG995 (8897)."""

    def __init__(
        self,
        store: SortRunStore,
        camera_url: str = "http://127.0.0.1:8890",
        chute_url: str = "http://127.0.0.1:8898",
        lid_url: str = "http://127.0.0.1:8897",
        http_client: HttpJsonClient | None = None,
    ):
        self.store = store
        self.camera_url = camera_url.rstrip("/")
        self.chute_url = chute_url.rstrip("/")
        self.lid_url = lid_url.rstrip("/")
        self.http = http_client or HttpJsonClient()

        self._lock = threading.Lock()
        self._running = False
        self._abort_requested = False
        self._cached_servo_state: dict = {}
        self._cached_camera_health: dict = {}
        self._last_health_check = 0.0
        # Sensör durumları (0: Giriş, 1..5: Kutu 1..5) — 24 cm boş referans, <=4 cm 3 ardışık okumada uyarı
        self._sensor_states: dict[str, dict] = {}
        self._warn_streaks: dict[str, tuple[int, int]] = {}  # (low_streak, high_streak)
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

        servo_info = {"ok": False}
        try:
            s_chute = self.http.get_json(f"{self.chute_url}/api/state", timeout=1.2)
            st = s_chute.get("status") or {}
            servo_info = {
                "ok": True,
                "connected": bool(s_chute.get("connected")),
                "fw_ready": bool(s_chute.get("fw_ready")),
                "port": s_chute.get("port", "COM8"),
                "chute_pin": st.get("pin", 25),
                "lid_pin": st.get("lid_pin", 26),
                "bins": st.get("bins") or [30, 60, 90, 120, 150],
                "active_bin": st.get("active_bin", 3),
                "chute_angle": st.get("angle", 90),
                "lid_closed": st.get("lid_closed", 180),
                "lid_open": st.get("lid_open", 135),
                "lid_hold_ms": st.get("lid_hold_ms", 3000),
                "state_text": st.get("state", ""),
            }
        except Exception as exc:
            servo_info = {"ok": False, "error": str(exc)}

        with self._lock:
            self._cached_camera_health = cam_info
            self._cached_servo_state = servo_info
            self._last_health_check = now
        return self._build_health_snapshot()

    def _build_health_snapshot(self) -> dict:
        with self._lock:
            cam = dict(self._cached_camera_health)
            srv = dict(self._cached_servo_state)
        bins_angles = srv.get("bins") or [30, 60, 90, 120, 150]
        enriched_bins = []
        for idx, bdef in enumerate(BIN_DEFINITIONS):
            angle = bins_angles[idx] if idx < len(bins_angles) else 90
            enriched_bins.append({**bdef, "angle": angle})
        return {"camera": cam, "servo": srv, "bins": enriched_bins}

    def get_state(self) -> dict:
        snapshot = self.refresh_health(force=False)
        with self._lock:
            active = json.loads(json.dumps(self.active_run))
            running = self._running
            sensors = json.loads(json.dumps(self._sensor_states))
        return {
            "running": running,
            "health": snapshot,
            "sensors": sensors,
            "active_run": active,
            "summary": self.store.summary(),
            "recent": self.store.recent(30),
        }

    def _ingest_firmware_sensors(self, raw_sensors: dict) -> dict:
        EMPTY_CM = 24.0
        WARN_CM = 4.0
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

    def measure_sensors(self, mask: int) -> dict:
        mask = int(mask) & 0x3F
        if mask <= 0:
            raise ValueError("En az bir sensör seçilmelidir.")
        if self.is_running():
            return {"ok": False, "busy": True, "error": "Servo işlemi sürerken sensör ölçümü bekletiliyor."}

        # Tek sensörse MEASURE <idx>, birden fazlaysa MEASURESET <mask>
        single_idx = None
        for i in range(6):
            if mask == (1 << i):
                single_idx = i
                break
        cmd = f"MEASURE {single_idx}" if single_idx is not None else f"MEASURESET {mask}"

        resp = self.http.post_json(
            f"{self.chute_url}/api/command",
            {"cmd": cmd, "wait_complete": False},
            timeout=5.0,
        )
        if not resp.get("ok"):
            self._ensure_servo_live()
            resp = self.http.post_json(
                f"{self.chute_url}/api/command",
                {"cmd": cmd, "wait_complete": False},
                timeout=5.0,
            )
        if not resp.get("ok"):
            return {"ok": False, "error": resp.get("error", "Sensör ölçümü alınamadı.")}

        st = resp.get("status") or {}
        sensors = self._ingest_firmware_sensors(st.get("sensors") or {})
        return {"ok": True, "sensors": sensors}

    def stop_all(self) -> dict:
        with self._lock:
            self._abort_requested = True
            if self._running:
                self.active_run["phase"] = "aborted"
                self.active_run["message"] = "Acil durdurma gönderildi — motor sinyalleri kesiliyor."
        try:
            resp = self.http.post_json(
                f"{self.lid_url}/api/command",
                {"cmd": "STOP", "wait_complete": False},
                timeout=3.0,
            )
            return {"ok": True, "servo_response": resp}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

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
                "message": "Adım 1/3: ESP32-CAM fotoğraf çekiyor ve v5 modeli analiz ediyor..."
                if actuate
                else "ESP32-CAM fotoğraf çekiyor ve v5 modeli analiz ediyor (motorsuz kip)...",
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
        """Verify live serial handle with passive STATUS; reconnect once if USB handle went stale."""
        bins_angles = [30, 60, 90, 120, 150]
        servo_state = self.http.get_json(f"{self.chute_url}/api/state", timeout=2.5)
        port_name = servo_state.get("port") or "COM8"
        ports = servo_state.get("ports") or []
        if not any(str(p.get("device", "")).upper() == str(port_name).upper() for p in ports):
            cp210x = [
                p["device"]
                for p in ports
                if "CP210" in str(p.get("description", "")).upper()
                or "SILICON LABS" in str(p.get("description", "")).upper()
            ]
            if len(cp210x) == 1:
                port_name = cp210x[0]

        live_ok = False
        if servo_state.get("connected") and servo_state.get("fw_ready"):
            probe = self.http.post_json(
                f"{self.chute_url}/api/command",
                {"cmd": "STATUS", "wait_complete": False},
                timeout=3.5,
            )
            live_ok = bool(probe.get("ok"))

        if not live_ok:
            time.sleep(0.35)
            self.http.post_json(
                f"{self.chute_url}/api/connect",
                {"port": port_name},
                timeout=8.0,
            )
            servo_state = self.http.get_json(f"{self.chute_url}/api/state", timeout=2.5)
            if not servo_state.get("connected") or not servo_state.get("fw_ready"):
                raise RuntimeError(
                    f"Servo kartı ({port_name} / BTU_SERVO_ROLES_V4) yeniden bağlanamadı. "
                    "USB kablosunu kontrol edin."
                )

        st = (self.http.get_json(f"{self.chute_url}/api/state", timeout=2.5).get("status")) or {}
        if st.get("pin") != 25:
            self.http.post_json(
                f"{self.chute_url}/api/command",
                {"cmd": "PINS 25", "wait_complete": True},
                timeout=4.0,
            )
            st["pin"] = 25
        bins_angles = st.get("bins") or bins_angles
        with self._lock:
            self._cached_servo_state.update(
                {
                    "ok": True,
                    "connected": True,
                    "fw_ready": True,
                    "port": port_name,
                    "chute_pin": st.get("pin", 25),
                    "lid_pin": st.get("lid_pin", 26),
                    "bins": bins_angles,
                    "lid_closed": st.get("lid_closed", 180),
                    "lid_open": st.get("lid_open", 130),
                    "lid_hold_ms": st.get("lid_hold_ms", 3000),
                }
            )
        return bins_angles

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
            bins_angles = [30, 60, 90, 120, 150]
            if actuate:
                s0 = self.http.get_json(f"{self.chute_url}/api/state", timeout=2.5)
                bins_angles = ((s0.get("status") or {}).get("bins")) or bins_angles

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

            # 2. Kamera flaşı USB sıfırlaması yapmış olabileceğinden hareket öncesi pasif STATUS ile COM8'i doğrula/tazelenmiş tanıtıcı aç
            bins_angles = self._ensure_servo_live()
            target_angle = bins_angles[target_bin - 1] if len(bins_angles) >= target_bin else target_angle
            record["target_angle"] = target_angle
            self._update_active(target_angle=target_angle)

            # 2b. SG90 Kanal Yönlendirme (Kutu 1..5)
            self._update_active(
                phase="rotating_chute",
                message=(
                    f"Adım 2/3: {target_label} (%{score * 100:.1f}) algılandı → "
                    f"SG90 kanal Kutu {target_bin}'e ({target_angle}°) dönüyor..."
                ),
            )
            t_chute0 = time.perf_counter()
            chute_resp = self.http.post_json(
                f"{self.chute_url}/api/command",
                {"cmd": f"BIN {target_bin}", "wait_complete": True},
                timeout=28.0,
            )
            chute_ms = round((time.perf_counter() - t_chute0) * 1000.0, 1)
            record["chute_ms"] = chute_ms
            self._update_active(chute_ms=chute_ms)

            if not chute_resp.get("ok"):
                raise RuntimeError(
                    f"Kanal Kutu {target_bin}'e yönlendirilemedi (kapak güvenlik için açılmadı): "
                    f"{chute_resp.get('error', 'Bilinmeyen hata')}"
                )

            with self._lock:
                self._cached_servo_state["active_bin"] = target_bin
                self._cached_servo_state["chute_angle"] = target_angle

            if self._is_aborted():
                record["status"] = "aborted"
                record["error"] = "Kanal hareketi sırasında durduruldu; kapak açılmadı."
                record["total_ms"] = round((time.perf_counter() - t_start) * 1000.0, 1)
                self._update_active(
                    phase="aborted",
                    message="İşlem durduruldu — kapak açılmadı.",
                    total_ms=record["total_ms"],
                )
                self.store.save(record)
                return

            # 3. MG995 Hazne Kapağı Aç -> Bekle -> Kapat -> 5 sn Tut (kanal hareketi bittikten sonra kısa sönümleme)
            time.sleep(0.2)
            self._update_active(
                phase="cycling_lid",
                message=(
                    f"Adım 3/3: Kanal Kutu {target_bin}'e hizalandı → "
                    f"MG995 kapak açılıyor, atık bırakılıyor ve kapatılıyor..."
                ),
            )
            t_lid0 = time.perf_counter()
            lid_resp = self.http.post_json(
                f"{self.lid_url}/api/command",
                {"cmd": "CYCLE", "wait_complete": True},
                timeout=30.0,
            )
            lid_ms = round((time.perf_counter() - t_lid0) * 1000.0, 1)
            record["lid_ms"] = lid_ms
            self._update_active(lid_ms=lid_ms)

            if not lid_resp.get("ok"):
                raise RuntimeError(
                    f"Kapak çevrimi tamamlanamadı: {lid_resp.get('error', 'Bilinmeyen hata')}"
                )

            if self._is_aborted():
                record["status"] = "aborted"
                record["error"] = "Kapak çevrimi sırasında durduruldu."
                record["total_ms"] = round((time.perf_counter() - t_start) * 1000.0, 1)
                self._update_active(
                    phase="aborted",
                    message="Kapak çevrimi sırasında durduruldu.",
                    total_ms=record["total_ms"],
                )
                self.store.save(record)
                return

            total_ms = round((time.perf_counter() - t_start) * 1000.0, 1)
            record["status"] = "completed"
            record["total_ms"] = total_ms
            self._update_active(
                phase="completed",
                message=(
                    f"Tamamlandı: {target_label} (%{score * 100:.1f}) → "
                    f"Kutu {target_bin} ({target_angle}°) içine başarıyla ayrıldı!"
                ),
                total_ms=total_ms,
            )
            self.store.save(record)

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
        finally:
            with self._lock:
                self._running = False

    def reconnect_servo(self, port: str = "COM8") -> dict:
        resp = self.http.post_json(
            f"{self.chute_url}/api/connect",
            {"port": port},
            timeout=6.0,
        )
        state = self.http.get_json(f"{self.chute_url}/api/state", timeout=2.5)
        st = state.get("status") or {}
        if state.get("connected") and state.get("fw_ready") and st.get("pin") != 25:
            self.http.post_json(
                f"{self.chute_url}/api/command",
                {"cmd": "PINS 25", "wait_complete": True},
                timeout=4.0,
            )
        self.refresh_health(force=True)
        return {"ok": bool(state.get("connected") and state.get("fw_ready")), "connect": resp}

    def manual_bin_move(self, bin_num: int, cycle_lid: bool = False) -> dict:
        if bin_num not in (1, 2, 3, 4, 5):
            raise ValueError("Kutu numarası 1..5 arasında olmalıdır.")
        with self._lock:
            if self._running:
                raise RuntimeError("Otomatik işlem çalışırken manuel komut gönderilemez.")
            self._running = True
            self._abort_requested = False
        try:
            r_chute = self.http.post_json(
                f"{self.chute_url}/api/command",
                {"cmd": f"BIN {bin_num}", "wait_complete": True},
                timeout=28.0,
            )
            if not r_chute.get("ok"):
                return {"ok": False, "error": r_chute.get("error", "Kanal hatası")}
            if cycle_lid and not self._is_aborted():
                r_lid = self.http.post_json(
                    f"{self.lid_url}/api/command",
                    {"cmd": "CYCLE", "wait_complete": True},
                    timeout=30.0,
                )
                if not r_lid.get("ok"):
                    return {"ok": False, "error": r_lid.get("error", "Kapak hatası")}
            return {"ok": True, "bin": bin_num, "cycled_lid": bool(cycle_lid)}
        finally:
            with self._lock:
                self._running = False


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

        self._send_json(404, {"ok": False, "error": "Adres bulunamadı."})


def main() -> None:
    parser = argparse.ArgumentParser(description="BTU Otomatik Tanıma ve Ayırma Analiz Sunucusu")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8899)
    parser.add_argument("--camera-url", default="http://127.0.0.1:8890")
    parser.add_argument("--chute-url", default="http://127.0.0.1:8898")
    parser.add_argument("--lid-url", default="http://127.0.0.1:8897")
    parser.add_argument("--store", type=Path, default=DEFAULT_STORE)
    args = parser.parse_args()

    store = SortRunStore(args.store)
    orchestrator = AutoSortOrchestrator(
        store=store,
        camera_url=args.camera_url,
        chute_url=args.chute_url,
        lid_url=args.lid_url,
    )
    orchestrator.refresh_health(force=True)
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
