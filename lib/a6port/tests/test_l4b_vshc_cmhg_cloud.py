"""Tests: L4b VSHC + CMHG cloud scaffolds (ENABLE=false; no day-rate mint)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.capacity_margin_headroom_gate import (  # noqa: E402
    MarginSnapshot,
    assert_cmhg_redlines,
    build_cmhg_scaffold_pack,
    gate_capacity_margin,
)
from a6port.vps_self_heal_restart_contract import (  # noqa: E402
    RestartState,
    assert_vshc_redlines,
    build_vshc_scaffold_pack,
    step_restart_contract,
)


class TestL4bVshcCmhgCloud(unittest.TestCase):
    def test_vshc_full_restart_cycle(self) -> None:
        st = RestartState()
        a = step_restart_contract(stale_sec=10.0, state=st)
        self.assertEqual(a["phase"], "NOMINAL")
        self.assertEqual(a["intent"], "HOLD_NOMINAL")

        b = step_restart_contract(stale_sec=400.0, state=st)
        self.assertEqual(b["phase"], "DETECT")
        self.assertEqual(b["fault"], "stale_heartbeat")

        c = step_restart_contract(stale_sec=400.0, state=st)
        self.assertEqual(c["phase"], "DRAIN")

        d = step_restart_contract(process_alive=False, state=st)
        self.assertEqual(d["phase"], "RESTART")

        e = step_restart_contract(equity_feeds_agree=False, state=st)
        self.assertEqual(e["phase"], "RECONCILE")
        self.assertEqual(e["intent"], "RESTART_DONE_RECONCILE")

        # Still disagreeing while in RECONCILE → sticky hold (no ENABLE bypass)
        e2 = step_restart_contract(equity_feeds_agree=False, state=st)
        self.assertEqual(e2["phase"], "RECONCILE")
        self.assertEqual(e2["intent"], "HOLD_RECONCILE_DRIFT")

        f = step_restart_contract(equity_feeds_agree=True, state=st)
        self.assertEqual(f["phase"], "RESUME_PAPER")

        g = step_restart_contract(state=st)
        self.assertEqual(g["phase"], "NOMINAL")
        self.assertEqual(g["intent"], "RESUME_PAPER_TO_NOMINAL")

    def test_vshc_process_dead_detect(self) -> None:
        st = RestartState()
        out = step_restart_contract(process_alive=False, state=st)
        self.assertEqual(out["phase"], "DETECT")
        self.assertEqual(out["fault"], "process_dead")
        self.assertFalse(out["ENABLE"])
        self.assertFalse(out["day_rate_minted"])

    def test_vshc_pack_smoke(self) -> None:
        pack = build_vshc_scaffold_pack()
        assert_vshc_redlines(pack)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["order_send"])
        self.assertFalse(pack["is_heartbeat_rename"])
        self.assertFalse(pack["day_rate_minted"])
        self.assertTrue(pack["path"]["ok"])
        self.assertIn("DETECT_FAULT", pack["path"]["intents"])
        self.assertIn("RESUME_PAPER_TO_NOMINAL", pack["path"]["intents"])
        self.assertAlmostEqual(float(pack["claimable_holds_ptisrc"]), 0.002782, places=5)

    def test_vshc_refuse_heartbeat_rename(self) -> None:
        bad = build_vshc_scaffold_pack()
        bad["is_heartbeat_rename"] = True
        with self.assertRaises(AssertionError):
            assert_vshc_redlines(bad)

    def test_vshc_refuse_enable(self) -> None:
        bad = build_vshc_scaffold_pack()
        bad["ENABLE"] = True
        with self.assertRaises(AssertionError):
            assert_vshc_redlines(bad)

    def test_cmhg_allow_throttle_freeze(self) -> None:
        allow = gate_capacity_margin(
            MarginSnapshot(10_000.0, 6_000.0, 2_000.0, 20_000.0, 0.20)
        )
        self.assertEqual(allow["intent"], "ALLOW")
        self.assertAlmostEqual(allow["allowed_risk_up_share"], 0.20, places=5)
        self.assertFalse(allow["freeze_new"])

        throttle = gate_capacity_margin(
            MarginSnapshot(10_000.0, 4_200.0, 14_000.0, 20_000.0, 0.20)
        )
        self.assertEqual(throttle["intent"], "THROTTLE")
        self.assertAlmostEqual(throttle["allowed_risk_up_share"], 0.10, places=5)
        self.assertTrue(throttle["throttle"])

        freeze = gate_capacity_margin(
            MarginSnapshot(10_000.0, 2_500.0, 17_500.0, 20_000.0, 0.20)
        )
        self.assertEqual(freeze["intent"], "FREEZE_NEW")
        self.assertEqual(freeze["allowed_risk_up_share"], 0.0)
        self.assertTrue(freeze["freeze_new"])

    def test_cmhg_pack_smoke(self) -> None:
        pack = build_cmhg_scaffold_pack()
        assert_cmhg_redlines(pack)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["gap_x_as_day_rate"])
        self.assertFalse(pack["is_hub_ab_headroom_accounting"])
        self.assertFalse(pack["day_rate_minted"])
        self.assertTrue(pack["path"]["ok"])
        self.assertTrue(pack["path"]["any_freeze"])
        self.assertTrue(pack["path"]["any_throttle"])
        self.assertEqual(pack["path"]["intents"], ["ALLOW", "THROTTLE", "FREEZE_NEW"])
        self.assertAlmostEqual(float(pack["claimable_holds_ptisrc"]), 0.002782, places=5)

    def test_cmhg_refuse_gap_x_as_day_rate(self) -> None:
        bad = build_cmhg_scaffold_pack()
        bad["gap_x_as_day_rate"] = True
        with self.assertRaises(AssertionError):
            assert_cmhg_redlines(bad)

    def test_cmhg_refuse_hub_ab_collapse(self) -> None:
        bad = build_cmhg_scaffold_pack()
        bad["is_hub_ab_headroom_accounting"] = True
        with self.assertRaises(AssertionError):
            assert_cmhg_redlines(bad)

    def test_neither_mints_day_rate(self) -> None:
        v = build_vshc_scaffold_pack()
        c = build_cmhg_scaffold_pack()
        self.assertFalse(v["day_rate_minted"])
        self.assertFalse(c["day_rate_minted"])
        self.assertFalse(v["fake_24_cell"])
        self.assertFalse(c["fake_24_cell"])
        self.assertEqual(v["claimable_holds_ptisrc"], c["claimable_holds_ptisrc"])


if __name__ == "__main__":
    unittest.main()
