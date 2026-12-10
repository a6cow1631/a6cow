"""Unit tests for EquityRiskScale + gap accounting (no ENABLE)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.equity_gap_accounting import (  # noqa: E402
    W33_SEALED_DAILY_RATE,
    absolute_daily_profit,
    build_accounting_pack,
    compound_path_table,
    equity_for_daily_profit,
)
from a6port.equity_risk_scale import (  # noqa: E402
    PROD_PROFILE,
    RESEARCH_40_PROFILE,
    EquityRiskScale,
    RiskScaleEvent,
)


class TestEquityTargetScale(unittest.TestCase):
    def test_steps_every_25pct(self) -> None:
        eng = EquityRiskScale(PROD_PROFILE)
        # 0% growth → scale 1.0
        self.assertAlmostEqual(eng.equity_target_scale(10_000), 1.0)
        # +24% → still 0 steps
        self.assertAlmostEqual(eng.equity_target_scale(12_400), 1.0)
        # +25% → 1 step → 1.25
        self.assertAlmostEqual(eng.equity_target_scale(12_500), 1.25)
        # +50% → 2 steps → 1.50
        self.assertAlmostEqual(eng.equity_target_scale(15_000), 1.50)
        # Cap at max_scale 3.0: growth needing >8 steps
        self.assertAlmostEqual(eng.equity_target_scale(100_000), 3.0)

    def test_evaluate_scale_up_event(self) -> None:
        eng = EquityRiskScale(PROD_PROFILE)
        s0 = eng.evaluate(10_000, 10_000, mdd_pct=0.0)
        self.assertEqual(s0.event, RiskScaleEvent.NONE)
        s1 = eng.evaluate(12_500, 12_500, mdd_pct=0.0)
        self.assertEqual(s1.event, RiskScaleEvent.UP)
        self.assertAlmostEqual(s1.scale_factor, 1.25)
        self.assertAlmostEqual(s1.effective_risk, 0.01 * 1.25)
        self.assertTrue(s1.block_new_entries)  # ENABLE=false
        self.assertFalse(s1.ENABLE)
        self.assertFalse(s1.AllowSend)


class TestMddDegradeProd8(unittest.TestCase):
    def test_linear_degrade_and_hard_stop(self) -> None:
        eng = EquityRiskScale(PROD_PROFILE)
        # Peak $20k → growth target 2.0; then apply MDD overlay on same equity
        # via explicit mdd_pct while holding equity (isolates overlay math).
        eng.evaluate(20_000, 20_000, mdd_pct=0.0)
        target = eng.scale
        self.assertAlmostEqual(target, 2.0)

        mid = eng.evaluate(20_000, 20_000, mdd_pct=0.07)
        # 7% is halfway between 6% and 8% → midway to min_scale 0.5
        expected = target + (0.50 - target) * ((0.07 - 0.06) / (0.08 - 0.06))
        self.assertAlmostEqual(mid.scale_factor, expected, places=6)
        self.assertEqual(mid.event, RiskScaleEvent.DOWN)

        hard = eng.evaluate(20_000, 20_000, mdd_pct=0.08)
        self.assertEqual(hard.event, RiskScaleEvent.HARD_STOP)
        self.assertAlmostEqual(hard.scale_factor, 0.50)
        self.assertTrue(hard.hard_stop)
        self.assertTrue(eng.hard_latched)

        # Latched: even if MDD recovers, stays floor + hard
        recover = eng.evaluate(20_000, 20_000, mdd_pct=0.0)
        self.assertTrue(recover.hard_stop)
        self.assertAlmostEqual(recover.scale_factor, 0.50)


class TestMddDegradeResearch40(unittest.TestCase):
    def test_research_hard_at_40(self) -> None:
        eng = EquityRiskScale(RESEARCH_40_PROFILE)
        eng.evaluate(20_000, 20_000, mdd_pct=0.0)
        # 8% must NOT hard-stop on research profile
        soft = eng.evaluate(20_000 * 0.92, 20_000, mdd_pct=0.08)
        self.assertFalse(soft.hard_stop)
        self.assertNotEqual(soft.event, RiskScaleEvent.HARD_STOP)

        hard = eng.evaluate(20_000 * 0.60, 20_000, mdd_pct=0.40)
        self.assertEqual(hard.event, RiskScaleEvent.HARD_STOP)
        self.assertAlmostEqual(hard.scale_factor, 0.50)


class TestDriftFreeze(unittest.TestCase):
    def test_freeze_holds_growth_target(self) -> None:
        eng = EquityRiskScale(PROD_PROFILE)
        eng.evaluate(10_000, 10_000, mdd_pct=0.0)
        frozen = eng.evaluate(15_000, 15_000, mdd_pct=0.0, drift_alert=True)
        self.assertEqual(frozen.event, RiskScaleEvent.FREEZE)
        self.assertAlmostEqual(frozen.target_scale, 1.0)
        self.assertAlmostEqual(frozen.scale_factor, 1.0)

        # MDD degrade still applies under freeze
        eng2 = EquityRiskScale(PROD_PROFILE)
        eng2.evaluate(15_000, 15_000, mdd_pct=0.0)
        scaled = eng2.scale
        down = eng2.evaluate(15_000 * 0.93, 15_000, mdd_pct=0.07, drift_alert=True)
        self.assertLess(down.scale_factor, scaled)
        self.assertTrue(down.freeze or down.event in {RiskScaleEvent.DOWN, RiskScaleEvent.FREEZE})


class TestGapAccounting(unittest.TestCase):
    def test_w33_capital_for_500(self) -> None:
        need = equity_for_daily_profit(500.0, W33_SEALED_DAILY_RATE)
        assert need is not None
        self.assertAlmostEqual(need, 500.0 / W33_SEALED_DAILY_RATE, places=2)
        # Lock table ≈ $591k
        self.assertAlmostEqual(need / 1000.0, 591.0, delta=1.5)

    def test_now_at_10k(self) -> None:
        pnl = absolute_daily_profit(10_000.0, W33_SEALED_DAILY_RATE)
        self.assertAlmostEqual(pnl, 8.46, places=2)

    def test_compound_path_no_fake_leverage(self) -> None:
        rows = compound_path_table()
        self.assertTrue(all(r["fake_leverage_used"] is False for r in rows))
        d500 = rows[0]
        self.assertGreater(d500["trading_days"], 4000)  # slow compound; not fake-lev shortcut

    def test_pack_red_lines(self) -> None:
        pack = build_accounting_pack()
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["AllowSend"])
        self.assertFalse(pack["fake_leverage_used"])
        self.assertFalse(pack["success_claim"])
        self.assertEqual(pack["red_lines"]["prod_mdd_hard"], 0.08)
        self.assertEqual(pack["red_lines"]["research_mdd_hard"], 0.40)
        # Sanity: 10k→591k at sealed rate
        days = pack["compound_path_from_10k_w33"][0]["trading_days"]
        self.assertIsNotNone(days)
        eq = 10_000.0 * ((1.0 + W33_SEALED_DAILY_RATE) ** float(days))
        self.assertAlmostEqual(
            eq,
            pack["compound_path_from_10k_w33"][0]["required_equity_usd"],
            delta=50.0,
        )


class TestRefuseEnable(unittest.TestCase):
    def test_refuse_enable_profile(self) -> None:
        from a6port.equity_risk_scale import RiskScaleProfile

        bad = RiskScaleProfile(
            name="bad",
            mdd_hard=0.08,
            mdd_degrade_start=0.06,
            enable=True,
        )
        with self.assertRaises(ValueError):
            EquityRiskScale(bad)


if __name__ == "__main__":
    unittest.main()
