"""Tests: MarketEdgeRegulator (MER). ENABLE=false; no fake leverage; no claimable mint."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.market_edge_regulator import (  # noqa: E402
    CLAIMABLE,
    MerSignals,
    assert_mer_redlines,
    build_mer_sealed_smoke_pack,
    default_sealed_book,
    regulate,
)


class TestMarketEdgeRegulator(unittest.TestCase):
    def test_sealed_smoke_pass(self) -> None:
        pack = build_mer_sealed_smoke_pack()
        assert_mer_redlines(pack)
        self.assertTrue(pack["pass"])
        self.assertFalse(pack["lift"])
        self.assertFalse(pack["claimable_upgraded"])
        self.assertFalse(pack["ENABLE"])
        self.assertAlmostEqual(pack["claimable_holds_ptisrc"], CLAIMABLE)
        self.assertTrue(pack["gates"]["shrink_on_stale"])
        self.assertTrue(pack["gates"]["claimable_stays_on_stale"])
        self.assertTrue(pack["gates"]["research_off_stale"])

    def test_stale_shrinks_budget(self) -> None:
        book = default_sealed_book()
        fresh = regulate(
            book,
            MerSignals(half_life_days=8.0, edge_proxy_recent=0.01),
        )
        stale = regulate(
            book,
            MerSignals(
                half_life_days=50.0,
                edsg_action="SUPPRESS_EMIT",
                surv_event="SURV_SCALE_DOWN",
                surv_scale=0.6,
            ),
            prior_mult=1.0,
        )
        self.assertLess(stale["edge_budget_mult"], fresh["edge_budget_mult"])
        self.assertLessEqual(stale["edge_budget_mult"], 1.0)

    def test_refuse_claimable_upgrade_flag(self) -> None:
        bad = build_mer_sealed_smoke_pack()
        bad["claimable_upgraded"] = True
        with self.assertRaises(AssertionError):
            assert_mer_redlines(bad)

    def test_refuse_mult_above_one(self) -> None:
        bad = build_mer_sealed_smoke_pack()
        bad["edge_budget_mult"] = 1.2
        with self.assertRaises(AssertionError):
            assert_mer_redlines(bad)


if __name__ == "__main__":
    unittest.main()
