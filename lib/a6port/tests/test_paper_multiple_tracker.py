"""Unit tests: paper seed→multiple tracker vs W33 (ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.equity_gap_accounting import W33_SEALED_DAILY_RATE, W33_SEED  # noqa: E402
from a6port.paper_multiple_tracker import (  # noqa: E402
    build_paper_multiple_pack,
    days_to_target_multiple,
    size_invariant_paths,
    track_seed_to_multiple,
)
from a6port.three_year_capability import (  # noqa: E402
    HORIZON_TRADING_DAYS,
    compound_multiple,
)


class TestTrackSeedToMultiple(unittest.TestCase):
    def test_day0_is_one_x(self) -> None:
        out = track_seed_to_multiple(horizon_days=5)
        day0 = out["checkpoints"][0]
        self.assertEqual(day0["day"], 0)
        self.assertAlmostEqual(day0["multiple"], 1.0, places=12)
        self.assertAlmostEqual(day0["equity"], W33_SEED, places=4)
        self.assertFalse(out["ENABLE"])
        self.assertFalse(out["fake_leverage_used"])
        self.assertFalse(out["success_claim_3y_100x"])

    def test_3y_matches_capability_compound(self) -> None:
        out = track_seed_to_multiple(horizon_days=HORIZON_TRADING_DAYS)
        expected = compound_multiple(W33_SEALED_DAILY_RATE, HORIZON_TRADING_DAYS)
        self.assertAlmostEqual(out["final_multiple"], expected, places=8)
        self.assertAlmostEqual(out["final_multiple"], 1.90, places=1)
        self.assertFalse(out["hits_100x_within_horizon"])
        self.assertFalse(out["hits_200x_within_horizon"])

    def test_rate_not_inflated(self) -> None:
        out = track_seed_to_multiple(horizon_days=252)
        self.assertAlmostEqual(out["daily_rate"], W33_SEALED_DAILY_RATE)
        self.assertAlmostEqual(out["daily_rate_pct"], 0.0846, places=4)


class TestSizeInvariant(unittest.TestCase):
    def test_same_multiple_different_dollars(self) -> None:
        si = size_invariant_paths(horizon_days=HORIZON_TRADING_DAYS)
        self.assertTrue(si["multiples_match"])
        self.assertTrue(si["absolute_dollars_differ"])
        for path in si["paths"]:
            self.assertAlmostEqual(
                path["final_multiple"], si["final_multiples"][0], places=9
            )


class TestDaysToTarget(unittest.TestCase):
    def test_100x_years_near_21_6(self) -> None:
        r = days_to_target_multiple(100.0)
        self.assertTrue(r["reachable"])
        assert r["years_trading"] is not None
        self.assertAlmostEqual(r["years_trading"], 21.6, places=0)

    def test_200x_years_near_24_9(self) -> None:
        r = days_to_target_multiple(200.0)
        self.assertTrue(r["reachable"])
        assert r["years_trading"] is not None
        self.assertAlmostEqual(r["years_trading"], 24.9, places=0)
        y100 = days_to_target_multiple(100.0)["years_trading"]
        assert y100 is not None
        self.assertGreater(r["years_trading"], y100)


class TestPackRedLines(unittest.TestCase):
    def test_pack_flags(self) -> None:
        pack = build_paper_multiple_pack()
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["AllowSend"])
        self.assertFalse(pack["fake_leverage_used"])
        self.assertFalse(pack["success_claim_3y_100x"])
        self.assertTrue(pack["edge_lift_pause"])
        self.assertTrue(pack["red_lines"]["no_new_edge_families"])
        self.assertTrue(pack["size_invariant"]["multiples_match"])
        self.assertLess(pack["path_3y_756d"]["final_multiple"], 3.0)
        self.assertEqual(pack["red_lines"]["prod_mdd_hard_pct"], 8.0)


if __name__ == "__main__":
    unittest.main()
