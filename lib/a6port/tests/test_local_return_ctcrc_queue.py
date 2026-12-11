"""Tests: local-return CTCRC queue runbook (ENABLE=false; no fake screen)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIB = ROOT / "lib"
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

import importlib.util  # noqa: E402

_QUEUE_PATH = LIB / "a6research" / "scripts" / "run_local_return_ctcrc_queue_v1.py"
_spec = importlib.util.spec_from_file_location("run_local_return_ctcrc_queue_v1", _QUEUE_PATH)
assert _spec and _spec.loader
queue = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(queue)


class TestLocalReturnCtcrcQueue(unittest.TestCase):
    def test_queue_order(self) -> None:
        codes = [s["code"] for s in queue.QUEUE]
        self.assertEqual(
            codes,
            [
                "CTCRC",
                "CTCARC",
                "QRSARC",
                "OTCRC",
                "OTCARC",
                "CTORC",
                "CTOARC",
                "MLPTIS",
                "HHSO",
            ],
        )

    def test_classify_blocked_is_stop(self) -> None:
        step = queue.QUEUE[0]
        outcome, reason = queue.classify_outcome(
            {
                "status": "THICK_EDGE_CTCRCHTF_BLOCKED_SELF_HOSTED",
                "blocked": True,
                "screen_ran": False,
                "ENABLE": False,
                "gate_relaxed": False,
                "n_declared": 24,
                "n_scanned": 0,
            },
            step,
        )
        self.assertEqual(outcome, "BLOCKED")
        self.assertIn("blocked", reason)

    def test_classify_gate_relaxed_fail(self) -> None:
        step = queue.QUEUE[0]
        outcome, _ = queue.classify_outcome(
            {
                "status": "THICK_EDGE_CTCRCHTF_FAMILY_EXHAUSTED",
                "screen_ran": True,
                "ENABLE": False,
                "gate_relaxed": True,
                "n_declared": 24,
                "n_scanned": 24,
                "n_pass": 0,
            },
            step,
        )
        self.assertEqual(outcome, "GATE_FAIL")

    def test_classify_exhausted_is_fail_continue(self) -> None:
        step = queue.QUEUE[0]
        outcome, _ = queue.classify_outcome(
            {
                "status": "THICK_EDGE_CTCRCHTF_FAMILY_EXHAUSTED",
                "screen_ran": True,
                "ENABLE": False,
                "gate_relaxed": False,
                "n_declared": 24,
                "n_scanned": 24,
                "n_pass": 0,
                "sleeve_is_stable_pass": False,
            },
            step,
        )
        self.assertEqual(outcome, "FAIL")

    def test_preflight_never_claims_screen(self) -> None:
        summary = queue.preflight_pack()
        self.assertFalse(summary["ENABLE"])
        self.assertFalse(summary["fake_24_cell"])
        self.assertFalse(summary["success_claim"])
        self.assertFalse(summary["success_claim_3y_100x"])
        self.assertEqual(summary["cloud_ops_day_rate_headroom"], 0)
        self.assertAlmostEqual(float(summary["claimable_holds_ptisrc"]), 0.002782, places=5)
        self.assertTrue(summary["all_runners_present"])
        self.assertTrue(summary["git_lfs_track_configured"])
        self.assertTrue(summary["queue_ps1"])

    def test_gitattributes_lfs_patterns(self) -> None:
        ga = (ROOT / ".gitattributes").read_text(encoding="utf-8")
        self.assertIn("sealed_cloud_pack_", ga)
        self.assertIn("filter=lfs", ga)

    def test_scripts_present(self) -> None:
        self.assertTrue((ROOT / "scripts" / "local_return_ctcrc_queue.ps1").is_file())
        self.assertTrue((ROOT / "scripts" / "local_return_ctcrc_queue.cmd").is_file())
        self.assertTrue((ROOT / "scripts" / "local_return_ctcrc_queue.sh").is_file())
        self.assertTrue(
            (ROOT / "lib" / "a6research" / "scripts" / "run_local_return_ctcrc_queue_v1.py").is_file()
        )


if __name__ == "__main__":
    unittest.main()
