"""Tests: L4 mechanism cloud scaffolds (ENABLE=false; no day-rate mint)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.kill_switch_ladder_dryrun import (  # noqa: E402
    KillState,
    assert_ksld_redlines,
    build_ksld_scaffold_pack,
    step_kill_ladder,
)
from a6port.multi_source_equity_reconcile_freeze import (  # noqa: E402
    EquityFeed,
    assert_mser_redlines,
    build_mser_scaffold_pack,
    reconcile_equity_feeds,
)
from a6port.paper_soak_integrity_auditor import (  # noqa: E402
    SoakTick,
    assert_psia_redlines,
    audit_soak_ticks,
    build_psia_scaffold_pack,
)
from a6port.session_order_risk_sequencer import (  # noqa: E402
    SlotAsk,
    assert_sors_redlines,
    build_sors_scaffold_pack,
    sequence_session_risk,
)


class TestL4MechanismCloud(unittest.TestCase):
    def test_sors_caps_and_reserves(self) -> None:
        pack = build_sors_scaffold_pack(risk_budget_money=300.0)
        assert_sors_redlines(pack)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["day_rate_minted"])
        self.assertFalse(pack["reopens_session_range_pause"])
        seq = pack["sequence"]
        self.assertTrue(seq["ok"])
        for row in seq["allotments"]:
            self.assertLessEqual(row["allotted_share"], 0.45 + 1e-6)
        # Asia already consumed 0.05; allotted should be < asked 0.40
        asia = next(r for r in seq["allotments"] if r["slot_id"] == "asia")
        self.assertLessEqual(asia["allotted_share"], 0.40 + 1e-6)

    def test_sors_refuse_session_range_reopen(self) -> None:
        bad = build_sors_scaffold_pack()
        bad["reopens_session_range_pause"] = True
        with self.assertRaises(AssertionError):
            assert_sors_redlines(bad)

    def test_sors_empty_asks(self) -> None:
        out = sequence_session_risk(100.0, [])
        self.assertEqual(out["reason"], "empty_ask_set")

    def test_ksld_sticky_escalate(self) -> None:
        st = KillState()
        a = step_kill_ladder(0.55, st)
        self.assertEqual(a["rung"], "freeze_new")
        self.assertEqual(a["intent"], "FREEZE_NEW")
        # Severity drops — sticky hold until clear
        b = step_kill_ladder(0.20, st)
        self.assertEqual(b["rung"], "freeze_new")
        self.assertTrue(str(b["intent"]).startswith("HOLD_"))
        c = step_kill_ladder(0.10, st, clear=True)
        self.assertEqual(c["rung"], "nominal")
        self.assertEqual(c["intent"], "CLEAR_TO_NOMINAL")

    def test_ksld_pack_smoke(self) -> None:
        pack = build_ksld_scaffold_pack()
        assert_ksld_redlines(pack)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["order_send"])
        self.assertFalse(pack["is_ers_dd_ladder"])
        self.assertFalse(pack["affects_ers_scale"])
        self.assertTrue(pack["path"]["ok"])
        self.assertIn("HARD_HALT", pack["path"]["intents"])

    def test_ksld_refuse_ers_collapse(self) -> None:
        bad = build_ksld_scaffold_pack()
        bad["affects_ers_scale"] = True
        with self.assertRaises(AssertionError):
            assert_ksld_redlines(bad)

    def test_psia_detects_faults(self) -> None:
        ticks = (
            SoakTick(0, 1000.0),
            SoakTick(1, 1200.0),  # jump
            SoakTick(2, 1201.0, orphan_fill=True, fill_id="o1"),
            SoakTick(3, 1202.0, enable_flag=True),
        )
        audit = audit_soak_ticks(ticks)
        self.assertTrue(audit["recommend_risk_freeze"])
        kinds = {f["kind"] for f in audit["faults"]}
        self.assertIn("equity_jump", kinds)
        self.assertIn("orphan_fill", kinds)
        self.assertIn("enable_latch_drift", kinds)
        pack = build_psia_scaffold_pack()
        assert_psia_redlines(pack)
        self.assertFalse(pack["ENABLE"])
        self.assertGreaterEqual(pack["audit"]["n_faults"], 1)

    def test_psia_refuse_success_claim(self) -> None:
        bad = build_psia_scaffold_pack()
        bad["success_claim"] = True
        with self.assertRaises(AssertionError):
            assert_psia_redlines(bad)

    def test_mser_freeze_on_drift(self) -> None:
        ok = reconcile_equity_feeds(
            (
                EquityFeed("broker", 10000.0),
                EquityFeed("paper", 10001.0),
                EquityFeed("ledger", 9999.5),
            )
        )
        self.assertFalse(ok["risk_freeze"])
        bad = reconcile_equity_feeds(
            (
                EquityFeed("broker", 10000.0),
                EquityFeed("paper", 9700.0),
            )
        )
        self.assertTrue(bad["risk_freeze"])
        self.assertEqual(bad["intent"], "RISK_FREEZE")
        pack = build_mser_scaffold_pack()
        assert_mser_redlines(pack)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["is_hub_sync_rename"])
        self.assertTrue(pack["drift_case"]["risk_freeze"])
        self.assertAlmostEqual(float(pack["claimable_holds_ptisrc"]), 0.002782, places=5)

    def test_mser_refuse_hub_sync_rename(self) -> None:
        bad = build_mser_scaffold_pack()
        bad["is_hub_sync_rename"] = True
        with self.assertRaises(AssertionError):
            assert_mser_redlines(bad)

    def test_sors_slot_ask_dataclass(self) -> None:
        asks = (SlotAsk("asia", 0.2), SlotAsk("london", 0.2), SlotAsk("ny", 0.2))
        out = sequence_session_risk(100.0, asks)
        self.assertTrue(out["ok"])
        self.assertAlmostEqual(out["sum_allotted_share"], 0.6, places=5)


if __name__ == "__main__":
    unittest.main()
