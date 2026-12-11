"""Tests: TradingBrain north-star orchestrator (ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.equity_gap_accounting import W33_SEALED_DAILY_RATE  # noqa: E402
from a6port.trading_brain import (  # noqa: E402
    CAPITAL_STAGES,
    EDGE_LIFT_PAUSE,
    S3_LARGE_BAND_FLOOR,
    S4_STABLE_500_EQUITY,
    brain_design_pack,
    build_brain_tick,
    classify_stage,
    equal_weight_alloc,
    implied_3y_multiple,
    sentence1_progress,
    sentence2_ready,
    serving_mode,
    stage_band_label,
    stage_ladder_ticks,
)


class TestCapitalStages(unittest.TestCase):
    def test_classify_seed_and_boundaries(self) -> None:
        self.assertEqual(classify_stage(10_000).stage_id, "S0")
        self.assertEqual(classify_stage(49_999).stage_id, "S0")
        self.assertEqual(classify_stage(50_000).stage_id, "S1")
        self.assertEqual(classify_stage(100_000).stage_id, "S2")
        self.assertEqual(classify_stage(350_000).stage_id, "S3")
        self.assertEqual(classify_stage(591_017).stage_id, "S4")
        self.assertEqual(classify_stage(1_182_033).stage_id, "S5")
        self.assertEqual(stage_band_label(1_000), "pre_S0_seed")
        self.assertEqual(stage_band_label(10_000), "S0")
        self.assertEqual(stage_band_label(50_000), "S1")

    def test_stage_targets_match_lock_geometry(self) -> None:
        by_id = {s.stage_id: s for s in CAPITAL_STAGES}
        self.assertAlmostEqual(by_id["S0"].target_equity, 10_000.0)
        self.assertEqual(by_id["S0"].serves, "compounding")
        self.assertEqual(by_id["S4"].serves, "stable_output")
        self.assertAlmostEqual(by_id["S4"].target_equity, 500.0 / W33_SEALED_DAILY_RATE, places=0)
        self.assertAlmostEqual(by_id["S5"].target_equity, 1000.0 / W33_SEALED_DAILY_RATE, places=0)


class TestBrainTick(unittest.TestCase):
    def test_seed_serves_sentence1_only(self) -> None:
        tick = build_brain_tick(10_000.0)
        self.assertEqual(tick.stage_id, "S0")
        self.assertEqual(tick.serving, "compounding")
        self.assertEqual(tick.success_north_star, ["small_to_large", "large_stable_output"])
        self.assertTrue(tick.core_ok)
        self.assertEqual(tick.regime_mode, "CORE_ONLY")
        self.assertEqual(tick.session_mode, "SESSION_PAUSED")
        self.assertTrue(EDGE_LIFT_PAUSE)
        self.assertFalse(tick.ENABLE)
        self.assertFalse(tick.success_claim_capital_scale)
        self.assertAlmostEqual(tick.kpi["expected_daily_pnl"], 8.46, places=2)
        self.assertAlmostEqual(tick.kpi["sentence1_progress"], 0.0, places=6)
        self.assertFalse(tick.kpi["sentence2_ready"])
        self.assertAlmostEqual(tick.kpi["implied_3y_multiple"], implied_3y_multiple(), places=4)
        self.assertLess(tick.kpi["implied_3y_multiple"], 2.0)  # W33 ≪ 100×
        self.assertGreater(tick.kpi["gap_daily_rate_to_100x"], 0.005)
        self.assertFalse(tick.kpi["capability_claim_100x_3y"])
        self.assertFalse(tick.kpi["fake_leverage_used"])

    def test_s3_enters_large_band(self) -> None:
        tick = build_brain_tick(S3_LARGE_BAND_FLOOR)
        self.assertEqual(tick.stage_id, "S3")
        self.assertEqual(tick.serving, "compounding")
        self.assertTrue(tick.kpi["sentence1_large_band"])
        self.assertAlmostEqual(tick.kpi["sentence1_progress"], 1.0, places=6)
        self.assertFalse(tick.kpi["sentence2_ready"])

    def test_s4_sentence2_ready_flag_not_claim(self) -> None:
        tick = build_brain_tick(591_017.0)
        self.assertEqual(tick.stage_id, "S4")
        self.assertEqual(tick.serving, "stable_output")
        self.assertTrue(tick.kpi["hits_500"])
        self.assertTrue(tick.kpi["sentence2_ready"])
        self.assertFalse(tick.success_claim_capital_scale)
        self.assertFalse(tick.ENABLE)

    def test_equal_weight_three_lines(self) -> None:
        rows = equal_weight_alloc(300.0)
        self.assertEqual(len(rows), 3)
        for r in rows:
            self.assertAlmostEqual(r["weight"], 1.0 / 3.0, places=6)
            self.assertAlmostEqual(r["line_risk_money"], 100.0, places=4)

    def test_sentence1_progress_mid(self) -> None:
        mid = (10_000.0 + S3_LARGE_BAND_FLOOR) / 2.0
        self.assertAlmostEqual(sentence1_progress(mid), 0.5, places=5)

    def test_hard_stop_serving_neither_blocks_sentence2(self) -> None:
        """HARD_STOP → serving=neither; sentence2_ready stays design-false."""
        equity = S4_STABLE_500_EQUITY
        peak = equity / 0.91  # ~9% MDD → prod 8% HARD_STOP
        tick = build_brain_tick(equity, peak_equity=peak)
        self.assertTrue(tick.risk["hard_stop"])
        self.assertEqual(tick.serving, "neither")
        self.assertFalse(tick.kpi["sentence2_ready"])
        self.assertFalse(tick.success_claim_capital_scale)
        self.assertFalse(tick.ENABLE)
        self.assertTrue(tick.exec["dry_run"])
        self.assertFalse(tick.exec["allow_send"])

    def test_sentence2_ready_helpers_match_lock(self) -> None:
        stage_s4 = classify_stage(S4_STABLE_500_EQUITY)
        self.assertEqual(serving_mode(stage_s4, hard_stop=False), "stable_output")
        self.assertEqual(serving_mode(stage_s4, hard_stop=True), "neither")
        self.assertTrue(
            sentence2_ready(S4_STABLE_500_EQUITY, 500.0, core_ok=True, hard_stop=False)
        )
        self.assertFalse(
            sentence2_ready(S4_STABLE_500_EQUITY, 500.0, core_ok=True, hard_stop=True)
        )
        self.assertFalse(
            sentence2_ready(S3_LARGE_BAND_FLOOR, 296.1, core_ok=True, hard_stop=False)
        )

    def test_design_pack_north_star(self) -> None:
        pack = brain_design_pack()
        self.assertEqual(pack["recommendation"], "YES_MINIMAL_ORCHESTRATOR")
        self.assertEqual(pack["status"], "CAPITAL_SCALE_DESIGN_COMPLETE")
        self.assertEqual(
            pack["success_north_star"],
            ["small_to_large", "large_stable_output"],
        )
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["success_claim_capital_scale"])
        self.assertFalse(pack["capability_claim_100x_3y"])
        self.assertTrue(pack["EDGE_LIFT_PAUSE"])
        self.assertEqual(len(pack["stage_ladder"]), 6)
        self.assertEqual(len(stage_ladder_ticks()), 6)


if __name__ == "__main__":
    unittest.main()
