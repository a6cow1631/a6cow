"""Tests: product core freeze + paper equity sim (ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.equity_gap_accounting import W33_SEALED_DAILY_RATE  # noqa: E402
from a6port.equity_risk_scale import PROD_PROFILE, RESEARCH_40_PROFILE  # noqa: E402
from a6port.paper_equity_sim import (  # noqa: E402
    build_paper_equity_pack,
    simulate_smooth_paper,
    simulate_stress_drawdown,
)
from a6port.product_core_freeze import (  # noqa: E402
    REQUIRED_CELLS,
    freeze_summary,
    validate_freeze,
)


class TestProductCoreFreeze(unittest.TestCase):
    def test_validate_ok(self) -> None:
        ok, errors = validate_freeze()
        self.assertTrue(ok, errors)
        summary = freeze_summary()
        self.assertEqual(summary["symbols"], ["EURUSD", "XAUUSD", "XAGUSD"])
        self.assertEqual(
            summary["cell_ids"],
            [REQUIRED_CELLS[s] for s in ("EURUSD", "XAUUSD", "XAGUSD")],
        )
        self.assertFalse(summary["ENABLE"])
        self.assertTrue(summary["no_new_edge_families"])


class TestPaperEquitySim(unittest.TestCase):
    def test_smooth_gap_at_seed(self) -> None:
        out = simulate_smooth_paper(horizon_days=5, profile=PROD_PROFILE)
        day0 = out["checkpoints"][0]
        self.assertAlmostEqual(day0["expected_daily_pnl"], 8.46, places=2)
        self.assertAlmostEqual(day0["gap_to_500"], 500.0 - 8.46, places=2)
        self.assertFalse(day0["hits_500"])
        self.assertTrue(day0["block_new_entries"])  # ENABLE=false
        self.assertFalse(out["ENABLE"])
        self.assertFalse(out["fake_leverage_used"])

    def test_scale_steps_with_equity_growth(self) -> None:
        # Enough days that equity grows ≥25% → scale ≥1.25
        # (1.000846)^n >= 1.25 → n ≈ ln(1.25)/ln(1.000846) ≈ 263
        out = simulate_smooth_paper(horizon_days=300, profile=PROD_PROFILE)
        final = out["final"]
        self.assertGreaterEqual(final["equity"] / 10_000.0, 1.25)
        self.assertGreaterEqual(final["scale_factor"], 1.25)
        # Day-rate claim still sealed — not scale-inflated
        self.assertAlmostEqual(
            final["expected_daily_pnl"],
            final["equity"] * W33_SEALED_DAILY_RATE,
            places=2,
        )

    def test_prod_hard_at_8_research_not(self) -> None:
        p = simulate_stress_drawdown(drawdown_target=0.08, profile=PROD_PROFILE)
        self.assertTrue(p["final_hard_stop"])
        r = simulate_stress_drawdown(drawdown_target=0.08, profile=RESEARCH_40_PROFILE)
        self.assertFalse(r["final_hard_stop"])
        r40 = simulate_stress_drawdown(drawdown_target=0.40, profile=RESEARCH_40_PROFILE)
        self.assertTrue(r40["final_hard_stop"])

    def test_pack_red_lines(self) -> None:
        pack = build_paper_equity_pack(horizon_days=63)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["success_claim"])
        self.assertFalse(pack["success_claim_daily_profit"])
        self.assertEqual(pack["red_lines"]["prod_mdd_hard"], 0.08)
        self.assertEqual(pack["red_lines"]["research_mdd_hard"], 0.40)
        self.assertAlmostEqual(pack["now_at_seed"]["expected_daily_pnl_usd"], 8.46, places=2)
        self.assertAlmostEqual(pack["now_at_seed"]["gap_to_daily_500_usd"], 491.54, places=2)


if __name__ == "__main__":
    unittest.main()
