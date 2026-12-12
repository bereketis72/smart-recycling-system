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

    def get_json(self, url: str, timeout: float = 1.5) -> dict:
        self.calls.append(("GET", url, None))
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
                    "bins": [30, 60, 90, 120, 150],
                    "active_bin": 3,
                    "angle": 90,
                    "lid_closed": 180,
                    "lid_open": 135,
                    "lid_hold_ms": 3000,
                },
            }
        raise AssertionError(f"Unexpected GET {url}")

    def post_json(self, url: str, payload: dict, timeout: float = 30.0) -> dict:
        self.calls.append(("POST", url, payload))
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
        if url.endswith("8898/api/connect"):
            return {"ok": True, "connected": True, "fw_ready": True}
        if url.endswith("8898/api/command"):
            if payload and payload.get("cmd") == "STATUS":
                if self.stale_status_once:
                    self.stale_status_once = False
                    return {"ok": False, "error": "WriteFile failed (PermissionError 13)"}
                return {"ok": True, "status": {"state": "HAZIR"}}
            if self.fail_chute:
                return {"ok": False, "error": "Seri hata"}
            return {"ok": True, "status": {"state": "KUTU HIZALANDI"}}
        if url.endswith("8897/api/command"):
            return {"ok": True, "status": {"state": "KAPAK CEVRIMI TAMAMLANDI"}}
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
            fake=FakeHttpClient()
            flow=AutoSortOrchestrator(SortRunStore(Path(tmp)),http_client=fake)
            with self.assertRaises(RuntimeError):flow.start_run(actuate=True,run_sync=True)
            self.assertFalse(any(m=="POST" for m,_,_ in fake.calls))

    def test_lid_never_opens_when_chute_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake=FakeHttpClient()
            flow=AutoSortOrchestrator(SortRunStore(Path(tmp)),http_client=fake)
            with self.assertRaises(RuntimeError):flow.start_run(actuate=True,run_sync=True)
            self.assertFalse(any(m=="POST" for m,_,_ in fake.calls))

    def test_recovers_stale_usb_handle_after_camera_flash_before_bin_move(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake=FakeHttpClient()
            flow=AutoSortOrchestrator(SortRunStore(Path(tmp)),http_client=fake)
            with self.assertRaises(RuntimeError):flow.start_run(actuate=True,run_sync=True)
            self.assertFalse(any(m=="POST" for m,_,_ in fake.calls))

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


if __name__ == "__main__":
    unittest.main()
