"""Tests: MarketEdgeRegulator v2 (accuracy-first)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.market_edge_regulator import (  # noqa: E402
    CLAIMABLE,
    MerPolicy,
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
        self.assertTrue(pack["gates"]["decision_ids_deterministic"])
        self.assertEqual(len(pack["decision_ids"]), len(pack["steps"]))

    def test_decision_replay_stable(self) -> None:
        book = default_sealed_book()
        sig = MerSignals(half_life_days=50.0, edsg_action="SUPPRESS_EMIT", surv_scale=0.6)
        a = regulate(book, sig, prior_mult=1.0, step_index=3)
        b = regulate(book, sig, prior_mult=1.0, step_index=3)
        self.assertEqual(a["decision_id"], b["decision_id"])
        self.assertIn("formula_terms", a["decision"])
        self.assertIn("features", a["decision"])
        self.assertLess(a["edge_budget_mult"], 1.0)

    def test_policy_rejects_leverage(self) -> None:
        with self.assertRaises(ValueError):
            MerPolicy(max_budget_mult=1.25)

    def test_refuse_claimable_upgrade_flag(self) -> None:
        bad = build_mer_sealed_smoke_pack()
        bad["claimable_upgraded"] = True
        with self.assertRaises(AssertionError):
            assert_mer_redlines(bad)

    def test_multi_session_flexible(self) -> None:
        book = default_sealed_book()
        for sess in ("asia", "london", "ny"):
            out = regulate(
                book,
                MerSignals(half_life_days=8.0, session=sess, edge_proxy_recent=0.01),
            )
            self.assertTrue(out["ok"])
            self.assertEqual(out["features"]["session"], sess)


if __name__ == "__main__":
    unittest.main()
