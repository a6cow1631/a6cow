"""Unit tests for three-year 100×–200× capability accounting (no ENABLE)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.equity_gap_accounting import W33_SEALED_DAILY_RATE  # noqa: E402
from a6port.three_year_capability import (  # noqa: E402
    HORIZON_TRADING_DAYS,
    build_capability_pack,
    cagr_for_multiple,
    capability_verdict,
    compound_multiple,
    daily_rate_for_multiple,
    edge_lift_needed,
    size_invariant_check,
    years_to_multiple,
)


class TestRequiredRates(unittest.TestCase):
    def test_100x_daily_and_cagr(self) -> None:
        r = daily_rate_for_multiple(100.0)
        self.assertAlmostEqual(r * 100.0, 0.6110, places=3)
        self.assertAlmostEqual(cagr_for_multiple(100.0) * 100.0, 364.16, places=1)
        # Invert: compound back to ~100×
        self.assertAlmostEqual(compound_multiple(r), 100.0, places=6)

    def test_200x_daily_and_cagr(self) -> None:
        r = daily_rate_for_multiple(200.0)
        self.assertAlmostEqual(r * 100.0, 0.7033, places=3)
        self.assertAlmostEqual(cagr_for_multiple(200.0) * 100.0, 484.80, places=1)
        self.assertAlmostEqual(compound_multiple(r), 200.0, places=6)


class TestW33Gap(unittest.TestCase):
    def test_current_core_not_enough_in_3y(self) -> None:
        have = compound_multiple(W33_SEALED_DAILY_RATE)
        self.assertLess(have, 3.0)
        self.assertGreater(have, 1.5)
        v = capability_verdict()
        self.assertFalse(v["reachable_100x_3y_with_current_core"])
        self.assertFalse(v["reachable_200x_3y_with_current_core"])

    def test_edge_lift_order(self) -> None:
        need_100 = daily_rate_for_multiple(100.0)
        need_200 = daily_rate_for_multiple(200.0)
        lift_100 = edge_lift_needed(need_100)
        lift_200 = edge_lift_needed(need_200)
        assert lift_100 is not None and lift_200 is not None
        self.assertAlmostEqual(lift_100, 7.22, places=1)
        self.assertAlmostEqual(lift_200, 8.31, places=1)
        self.assertGreater(lift_200, lift_100)

    def test_years_at_w33(self) -> None:
        y100 = years_to_multiple(100.0)
        y200 = years_to_multiple(200.0)
        assert y100 is not None and y200 is not None
        self.assertAlmostEqual(y100, 21.6, places=0)
        self.assertAlmostEqual(y200, 24.9, places=0)
        self.assertGreater(y200, y100)


class TestSizeInvariant(unittest.TestCase):
    def test_same_multiple_different_dollars(self) -> None:
        si = size_invariant_check(W33_SEALED_DAILY_RATE)
        self.assertTrue(si["multiples_match"])
        self.assertTrue(si["absolute_dollars_differ"])
        self.assertAlmostEqual(si["multiple_a"], si["multiple_b"])


class TestPackRedLines(unittest.TestCase):
    def test_pack_flags(self) -> None:
        pack = build_capability_pack()
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["AllowSend"])
        self.assertFalse(pack["fake_leverage_used"])
        self.assertFalse(pack["success_claim_3y_100x"])
        self.assertTrue(pack["edge_lift_pause"])
        self.assertEqual(pack["horizon"]["trading_days"], HORIZON_TRADING_DAYS)
        self.assertEqual(len(pack["banned_fake_leverage"]), 5)
        self.assertGreaterEqual(len(pack["required_modules"]), 5)


if __name__ == "__main__":
    unittest.main()
