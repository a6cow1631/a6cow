"""Tests: regime→sleeve/edge budget adaptive (REBA). ENABLE=false; no fake leverage."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.portfolio_risk_budget_allocator import SleeveBudgetAsk  # noqa: E402
from a6port.regime_edge_budget_adaptive import (  # noqa: E402
    CLAIMABLE,
    RegimeObs,
    RebaProfile,
    adapt_sleeve_asks,
    assert_reba_redlines,
    build_reba_scaffold_pack,
    classify_regime,
    edge_budget_mult,
    run_reba_step,
)


class TestRegimeEdgeBudgetAdaptive(unittest.TestCase):
    def test_scaffold_redlines(self) -> None:
        pack = build_reba_scaffold_pack()
        assert_reba_redlines(pack)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["AllowSend"])
        self.assertFalse(pack["day_rate_minted"])
        self.assertFalse(pack["fake_leverage"])
        self.assertAlmostEqual(pack["claimable_holds_ptisrc"], CLAIMABLE)
        self.assertGreaterEqual(len(pack["steps"]), 4)
        # Path must shrink under stale/underwater then stay ≤1.0
        mults = [float(s["edge_budget_mult"]) for s in pack["steps"]]
        self.assertLess(mults[2], mults[0])
        self.assertLessEqual(max(mults), 1.0 + 1e-9)

    def test_stale_classifies_shrink(self) -> None:
        c = classify_regime(
            RegimeObs(half_life_days=50.0, edsg_action="SUPPRESS_EMIT")
        )
        self.assertEqual(c["regime"], "STALE_SHRINK")
        m = edge_budget_mult("STALE_SHRINK", prior_mult=1.0)
        self.assertLess(m, 1.0)
        self.assertGreaterEqual(m, RebaProfile().min_budget_mult)

    def test_surv_hard_shrinks(self) -> None:
        c = classify_regime(
            RegimeObs(
                half_life_days=5.0,
                edsg_action="PASS_THROUGH",
                surv_event="SURV_HARD_STOP",
            )
        )
        self.assertEqual(c["regime"], "UNDERWATER_SHRINK")

    def test_fresh_tilts_research_ask(self) -> None:
        asks = (
            SleeveBudgetAsk("ptisrc_fade", "claimable", 0.70),
            SleeveBudgetAsk("research_sleeve", "research", 0.30),
        )
        adapted = adapt_sleeve_asks(asks, "FRESH_ALLOW")
        by_id = {a.sleeve_id: a.asked_share for a in adapted}
        self.assertGreater(by_id["research_sleeve"], 0.30)
        stale = adapt_sleeve_asks(asks, "STALE_SHRINK")
        by_s = {a.sleeve_id: a.asked_share for a in stale}
        self.assertGreater(by_s["ptisrc_fade"], by_s["research_sleeve"])

    def test_step_feeds_prba(self) -> None:
        asks = (
            SleeveBudgetAsk("ptisrc_fade", "claimable", 0.70),
            SleeveBudgetAsk("research_sleeve", "research", 0.30),
        )
        out = run_reba_step(
            RegimeObs(half_life_days=25.0, edsg_action="WARN"),
            asks,
            risk_budget_money=300.0,
        )
        self.assertTrue(out["ok"])
        self.assertEqual(out["classified"]["regime"], "AGING_CAUTION")
        self.assertLess(out["edge_budget_mult"], 1.0)
        shares = out["alloc"]["shares"]
        self.assertAlmostEqual(sum(shares.values()), 1.0, places=5)
        for sh in shares.values():
            self.assertLessEqual(sh, 0.50 + 1e-6)

    def test_refuse_fake_leverage_flag(self) -> None:
        bad = build_reba_scaffold_pack()
        bad["fake_leverage"] = True
        with self.assertRaises(AssertionError):
            assert_reba_redlines(bad)

    def test_refuse_budget_mult_above_one(self) -> None:
        bad = build_reba_scaffold_pack()
        bad["edge_budget_mult"] = 1.25
        with self.assertRaises(AssertionError):
            assert_reba_redlines(bad)


if __name__ == "__main__":
    unittest.main()
