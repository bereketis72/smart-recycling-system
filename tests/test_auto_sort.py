"""Unit tests for BTU automated recognition, chute routing, and lid release orchestrator."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from integrations.auto_sort.otomatik_ayirma_sitesi import (
    AutoSortOrchestrator,
    CATEGORY_TO_BIN,
    SortRunStore,
)


class FakeHttpClient:
    def __init__(
        self,
        category: str = "glass",
        score: float = 0.91,
        fail_chute: bool = False,
        stale_status_once: bool = False,
    ):
        self.category = category
        self.score = score
        self.fail_chute = fail_chute
        self.stale_status_once = stale_status_once
        self.calls: list[tuple[str, str, dict | None]] = []

    def get_json(self, url: str, timeout: float = 1.5, headers: dict | None = None) -> dict:
        self.calls.append(("GET", url, None))
        if url.endswith("8870/health"):
            return {"status": "ok", "storage": "mssql", "mode": "device"}
        if url.endswith("/health"):
            return {"serial_port": "COM5", "test_mode": False}
        if url.endswith("/api/state"):
            return {
                "connected": True,
                "fw_ready": True,
                "port": "COM8",
                "status": {
                    "pin": 25,
                    "lid_pin": 26,
                    "bins": [25, 60, 85, 120, 150],
                    "active_bin": 3,
                    "angle": 90,
                    "lid_closed": 180,
                    "lid_open": 135,
                    "lid_hold_ms": 3000,
                },
            }
        raise AssertionError(f"Unexpected GET {url}")

    def post_json(self, url: str, payload: dict, timeout: float = 30.0, headers: dict | None = None) -> dict:
        self.calls.append(("POST", url, payload))
        if url.endswith("8870/api/v1/events") or url.endswith("8870/api/v1/telemetry"):
            return {"created": True, "duplicate": False}
        if url.endswith("/capture"):
            return {
                "id": "11111111-2222-3333-4444-555555555555",
                "seconds": 0.8,
                "prediction": {
                    "category": self.category,
                    "label": "Test",
                    "score": self.score,
                    "decision": "candidate",
                    "model_version": "btu-mixed-mnv1-192-retrained-v5",
                    "inference_ms_pc": 12.4,
                    "scores": {
                        "paper": 0.02,
                        "plastic": 0.03,
                        "glass": 0.91,
                        "metal": 0.02,
                        "other": 0.02,
                    },
                },
            }
        if url.endswith("8897/api/connect") or url.endswith("8898/api/connect"):
            return {"ok": True, "connected": True, "fw_ready": True}
        if url.endswith("8897/api/command") or url.endswith("8898/api/command"):
            cmd = (payload or {}).get("cmd", "")
            if cmd.startswith("BIN "):
                if self.stale_status_once:
                    self.stale_status_once = False
                    return {"ok": False, "error": "WriteFile failed (PermissionError 13)"}
                if self.fail_chute:
                    return {"ok": False, "error": "Seri hata"}
                return {"ok": True, "status": {"state": "KUTU HIZALANDI"}}
            if cmd in ("LID1CYCLE", "LIDCYCLE", "CYCLE"):
                return {"ok": True, "status": {"state": "KAPAK CEVRIMI TAMAMLANDI"}}
            if cmd.startswith("MEASURESET "):
                cm = getattr(self, "entry_cm", 24.0)
                return {
                    "ok": True,
                    "status": {
                        "state": "SENSORLER OLCULDU",
                        "sensors": {"0": {"valid": True, "cm": cm, "echo_us": int(cm * 58), "seq": 1}},
                    },
                }
            return {"ok": True, "status": {"state": "HAZIR"}}
        raise AssertionError(f"Unexpected POST {url}")


class AutoSortOrchestratorTests(unittest.TestCase):
    def test_exact_user_bin_mapping(self):
        self.assertEqual(
            CATEGORY_TO_BIN,
            {
                "paper": 1,
                "plastic": 2,
                "glass": 3,
                "metal": 4,
                "other": 5,
            },
        )

    def test_each_material_routes_chute_first_then_cycles_lid(self):
        with tempfile.TemporaryDirectory() as tmp:
            for cat, expected_bin in CATEGORY_TO_BIN.items():
                fake = FakeHttpClient(category=cat)
                flow = AutoSortOrchestrator(SortRunStore(Path(tmp)), http_client=fake)
                res = flow.start_run(actuate=True, flash_capture=False, run_sync=True)
                self.assertEqual(res["phase"], "completed")
                self.assertEqual(res["target_bin"], expected_bin)
                cmds = [p.get("cmd") for m, u, p in fake.calls if m == "POST" and u.endswith("/api/command") and p]
                self.assertEqual(cmds, [f"BIN {expected_bin}", "LID1CYCLE"])

    def test_lid_never_opens_when_chute_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = FakeHttpClient(category="plastic", fail_chute=True)
            flow = AutoSortOrchestrator(SortRunStore(Path(tmp)), http_client=fake)
            res = flow.start_run(actuate=True, flash_capture=False, run_sync=True)
            self.assertEqual(res["phase"], "error")
            cmds = [p.get("cmd") for m, u, p in fake.calls if m == "POST" and u.endswith("/api/command") and p]
            self.assertNotIn("LID1CYCLE", cmds)

    def test_recovers_stale_usb_handle_after_camera_flash_before_bin_move(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = FakeHttpClient(category="paper", stale_status_once=True)
            flow = AutoSortOrchestrator(SortRunStore(Path(tmp)), http_client=fake)
            res = flow.start_run(actuate=True, flash_capture=True, run_sync=True)
            self.assertEqual(res["phase"], "completed")
            self.assertTrue(any(u.endswith("/api/connect") for m, u, _ in fake.calls if m == "POST"))

    def test_analyze_only_mode_does_not_move_motors(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SortRunStore(Path(tmp))
            fake = FakeHttpClient(category="metal")
            orch = AutoSortOrchestrator(store=store, http_client=fake)
            result = orch.start_run(actuate=False, flash_capture=False, run_sync=True)

            self.assertEqual(result["phase"], "completed")
            self.assertEqual(result["target_bin"], 4)
            post_urls = [u for m, u, _ in fake.calls if m == "POST"]
            self.assertEqual(post_urls, ["http://127.0.0.1:8890/capture"])

    def test_entry_sensor_auto_triggers_on_two_consecutive_hits_and_rearms_after_clear(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = FakeHttpClient(category="paper")
            fake.entry_cm = 12.0
            flow = AutoSortOrchestrator(SortRunStore(Path(tmp)), http_client=fake)
            self.assertTrue(flow.entry_auto_enabled)
            self.assertEqual(flow.entry_threshold_cm, 23.0)

            r1 = flow.poll_entry_sensor_once(settle_delay_s=0.0, run_sync=True)
            self.assertTrue(r1["triggered"])
            cmds = [p.get("cmd") for m, u, p in fake.calls if m == "POST" and u.endswith("/api/command") and p]
            self.assertIn("BIN 1", cmds)
            self.assertIn("LID1CYCLE", cmds)

            # Still occupied -> cooldown blocks immediate re-trigger; once cleared, rearms cleanly
            flow._entry_cooldown_until = 0.0
            r3 = flow.poll_entry_sensor_once(settle_delay_s=0.0, run_sync=True)
            self.assertFalse(r3["triggered"])
            fake.entry_cm = 45.0
            flow.poll_entry_sensor_once(settle_delay_s=0.0, run_sync=True)
            self.assertTrue(flow._entry_armed)

    def test_forwards_hardware_events_and_telemetry_and_blocks_full_bin(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = FakeHttpClient(category="paper")
            flow = AutoSortOrchestrator(
                SortRunStore(Path(tmp)),
                api_url="http://127.0.0.1:8870",
                http_client=fake,
            )
            res = flow.start_run(actuate=True, flash_capture=False, run_sync=True)
            self.assertEqual(res["phase"], "completed")
            api_events = [p for m, u, p in fake.calls if m == "POST" and u.endswith("/api/v1/events")]
            self.assertEqual(len(api_events), 1)
            self.assertEqual(api_events[0]["source"], "hardware")
            self.assertEqual(api_events[0]["status"], "sorted")
            self.assertEqual(api_events[0]["target_bin"], "paper")

            # Simulate 3 consecutive <= 4.0 cm readings on Bin 1 (paper) -> warning=True -> blocked
            for seq in (1, 2, 3):
                flow._ingest_firmware_sensors({"1": {"valid": True, "cm": 3.5, "echo_us": 200, "seq": seq}})
            flow._forward_telemetry_batch(flow.get_state()["sensors"], run_async=False)
            api_tel = [p for m, u, p in fake.calls if m == "POST" and u.endswith("/api/v1/telemetry")]
            self.assertEqual(len(api_tel), 1)
            self.assertEqual(api_tel[0]["category"], "paper")

            res_blocked = flow.start_run(actuate=True, flash_capture=False, run_sync=True)
            self.assertEqual(res_blocked["phase"], "error")
            api_events = [p for m, u, p in fake.calls if m == "POST" and u.endswith("/api/v1/events")]
            self.assertEqual(api_events[-1]["status"], "blocked")
            self.assertEqual(api_events[-1]["reason"], "bin_full")

    def test_empty_hopper_and_uncertain_predictions_block_servos(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = FakeHttpClient(category="paper", score=0.95)
            orig_post = fake.post_json

            def empty_post(url: str, payload: dict, timeout: float = 30.0, headers: dict | None = None) -> dict:
                res = orig_post(url, payload, timeout=timeout, headers=headers)
                if url.endswith("/capture"):
                    res["prediction"]["hopper_engine"] = True
                    res["prediction"]["hopper_empty"] = True
                return res

            fake.post_json = empty_post  # type: ignore[method-assign]
            flow = AutoSortOrchestrator(SortRunStore(Path(tmp)), http_client=fake)
            res_empty = flow.start_run(actuate=True, flash_capture=False, run_sync=True)
            self.assertEqual(res_empty["phase"], "error")
            self.assertIn("Hazne boş", res_empty["message"])
            cmds = [p.get("cmd") for m, u, p in fake.calls if m == "POST" and u.endswith("/api/command") and p]
            self.assertEqual(cmds, [])

            fake2 = FakeHttpClient(category="paper", score=0.38)
            orig_post2 = fake2.post_json

            def uncertain_post(url: str, payload: dict, timeout: float = 30.0, headers: dict | None = None) -> dict:
                res = orig_post2(url, payload, timeout=timeout, headers=headers)
                if url.endswith("/capture"):
                    res["prediction"]["hopper_engine"] = True
                    res["prediction"]["hopper_uncertain"] = True
                return res

            fake2.post_json = uncertain_post  # type: ignore[method-assign]
            flow2 = AutoSortOrchestrator(SortRunStore(Path(tmp)), http_client=fake2)
            res_unc = flow2.start_run(actuate=True, flash_capture=False, run_sync=True)
            self.assertEqual(res_unc["phase"], "error")
            self.assertIn("Belirsiz tahmin", res_unc["message"])
            cmds2 = [p.get("cmd") for m, u, p in fake2.calls if m == "POST" and u.endswith("/api/command") and p]
            self.assertEqual(cmds2, [])


if __name__ == "__main__":
    unittest.main()
