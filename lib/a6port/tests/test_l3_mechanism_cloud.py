"""Tests: L3 mechanism cloud scaffolds (ENABLE=false; no day-rate mint)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.cockroach_equity_band_transition import (  # noqa: E402
    BandState,
    assert_cebt_redlines,
    build_cebt_scaffold_pack,
    transition_step,
)
from a6port.edge_decay_staleness_gate import (  # noqa: E402
    assert_edsg_redlines,
    build_edsg_scaffold_pack,
    decide_staleness_gate,
    estimate_edge_half_life_days,
)
from a6port.execution_cost_wall_adaptive import (  # noqa: E402
    FillObs,
    adapt_participation,
    assert_ecwa_redlines,
    build_ecwa_scaffold_pack,
)
from a6port.portfolio_risk_budget_allocator import (  # noqa: E402
    SleeveBudgetAsk,
    allocate_portfolio_risk_budget,
    assert_prba_redlines,
    build_prba_scaffold_pack,
)


class TestL3MechanismCloud(unittest.TestCase):
    def test_prba_caps_concentration(self) -> None:
        pack = build_prba_scaffold_pack(risk_budget_money=300.0)
        assert_prba_redlines(pack)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["day_rate_minted"])
        self.assertFalse(pack["stacked_day_rate_claim"])
        shares = pack["alloc"]["shares"]
        self.assertAlmostEqual(sum(shares.values()), 1.0, places=5)
        for sh in shares.values():
            self.assertLessEqual(sh, 0.50 + 1e-6)
        # Claimable ask 0.70 must be capped.
        self.assertLessEqual(shares["ptisrc_session_order"], 0.50 + 1e-6)

    def test_prba_refuse_day_rate_claim(self) -> None:
        bad = build_prba_scaffold_pack()
        bad["stacked_day_rate_claim"] = 0.01
        with self.assertRaises(AssertionError):
            assert_prba_redlines(bad)

    def test_prba_empty_asks(self) -> None:
        out = allocate_portfolio_risk_budget(100.0, [])
        self.assertEqual(out["reason"], "empty_ask_set")

    def test_edsg_suppress_on_stale(self) -> None:
        g = decide_staleness_gate(50.0)
        self.assertEqual(g["action"], "SUPPRESS_EMIT")
        self.assertFalse(g["emit_claimable"])
        pack = build_edsg_scaffold_pack()
        assert_edsg_redlines(pack)
        self.assertFalse(pack["calendar_seasonality_entry"])
        self.assertFalse(pack["reopens_thick_edge_calendar_pause"])
        self.assertFalse(pack["ENABLE"])

    def test_edsg_half_life_estimate(self) -> None:
        # Peak then halves by step 10
        xs = [1.0] + [0.5] * 5
        est = estimate_edge_half_life_days(xs)
        self.assertTrue(est["ok"])
        self.assertEqual(est["half_life_days"], 1.0)

    def test_edsg_refuse_calendar_reopen(self) -> None:
        bad = build_edsg_scaffold_pack()
        bad["reopens_thick_edge_calendar_pause"] = True
        with self.assertRaises(AssertionError):
            assert_edsg_redlines(bad)

    def test_ecwa_shrinks_on_expensive_slip(self) -> None:
        fills = (
            FillObs(expected_cost_atr=0.2, realized_slip_atr=0.4),
            FillObs(expected_cost_atr=0.2, realized_slip_atr=0.4),
        )
        out = adapt_participation(fills)
        self.assertTrue(out["ok"])
        self.assertLess(out["participation"], 1.0)
        pack = build_ecwa_scaffold_pack()
        assert_ecwa_redlines(pack)
        self.assertFalse(pack["reopens_hcw_entry"])
        self.assertGreaterEqual(pack["cost_mult"], 1.5)

    def test_ecwa_refuse_gate_relax(self) -> None:
        bad = build_ecwa_scaffold_pack()
        bad["gate_relaxed"] = True
        with self.assertRaises(AssertionError):
            assert_ecwa_redlines(bad)

    def test_cebt_hysteresis_s0_s1(self) -> None:
        st = BandState(band="S0")
        # Below enter buffer — stay S0
        a = transition_step(50_500.0, st)  # 50k*1.02=51k
        self.assertEqual(a["band"], "S0")
        b = transition_step(51_500.0, st)
        self.assertEqual(b["band"], "S1")
        self.assertEqual(b["intent"], "ENTER_S1")
        # Chatter above exit buffer — hold S1
        c = transition_step(49_500.0, st)  # exit at 49k
        self.assertEqual(c["band"], "S1")
        d = transition_step(48_500.0, st)
        self.assertEqual(d["band"], "S0")
        self.assertEqual(d["intent"], "EXIT_S1_TO_S0")

    def test_cebt_pack_smoke(self) -> None:
        pack = build_cebt_scaffold_pack()
        assert_cebt_redlines(pack)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["success_claim"])
        self.assertAlmostEqual(float(pack["claimable_holds_ptisrc"]), 0.002782, places=5)
        self.assertTrue(pack["path"]["ok"])
        self.assertGreaterEqual(pack["path"]["n_transitions"], 1)

    def test_cebt_pre_s0(self) -> None:
        st = BandState(band="pre_S0_seed")
        r = transition_step(1_000.0, st)
        self.assertEqual(r["band"], "pre_S0_seed")
        r2 = transition_step(10_000.0, st)
        self.assertEqual(r2["band"], "S0")


if __name__ == "__main__":
    unittest.main()
